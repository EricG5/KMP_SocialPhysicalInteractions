"""Checkpointed paired evaluation. Run ONLY through d3_recut_rerun.

Stages implemented here: protocol, eight-fold baseline reproduction, paired
LOSO, x4 nulls, and paired order floors. Later stages are conditional on benefit.
"""
from functools import partial
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import scipy
from scipy.spatial import cKDTree

import eval.d1_arrival as A
import experiments.d3_loso as L
import experiments.d3_order_floor_v2 as F
from experiments.d2_kmp import demo16, in_sep_close, KMP_KW
from experiments.d3_admission import sets
from experiments.d3_contact_offset import run as offset_run
from experiments.d3_ref_construction import input_sorted_gmr_reference
from experiments.dataset_d3 import load_d3, subjects
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp
from kmp_core.kernel import gaussian_block
from kmp_core.kmp import KMP

ROOT = Path('notes/d3/relative_reference_eval')
OUT = ROOT / 'paired.json'
MEAN_ATOL_MM = 1e-9
COV_ATOL = 1e-10
COV_RTOL = 1e-8


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(value, indent=1, default=lambda x: x.tolist()))
    tmp.replace(path)


def load_corpus():
    ds, de, dc, feats, meta, sc, subj = [], [], [], [], [], [], []
    r_bars = []
    for s in subjects():
        segs, mm = load_d3(s)
        r_bars.append(A.calibrate_contact_surface(mm)['_r_bar'])
        for seg, m in zip(segs, mm):
            f = featurize_take(seg, m)
            d = demo16(f)
            ds.append(d[:, subsample_hold(f)[0]])
            de.append(d); dc.append(demo16(f, m, contact_inclusive=True))
            feats.append(f); meta.append(m); sc.append(A.scoring_seg(seg, m)); subj.append(s)
    return (ds, de, dc, feats, meta, sc), np.array(subj), np.mean(r_bars, axis=0)


def fingerprint(args, manifest):
    h = hashlib.sha256()
    for folder in ('experiments', 'kmp_core', 'eval', 'frames'):
        for p in sorted(Path(folder).rglob('*.py')):
            h.update(str(p).encode()); h.update(p.read_bytes())
    for collection in args[:3]:
        for d in collection:
            h.update(str(d.shape).encode()); h.update(np.ascontiguousarray(d).tobytes())
    h.update(json.dumps(manifest, sort_keys=True).encode())
    return h.hexdigest()


def fit_cached(tr_demos, policy, key, signature, scale=1.):
    path = ROOT / 'models' / (key + '.npz')
    start = time.monotonic()
    fn = lambda d: in_sep_close(d) * scale
    if path.exists():
        with np.load(path, allow_pickle=False) as z:
            if str(z['signature']) != signature:
                raise RuntimeError(f'Stale model checkpoint: {path}')
            kh = float(z['kh'])
            ref = [dict(s=s, mu=m, sigma=c) for s, m, c in zip(z['s'], z['mu'], z['sigma'])]
        model = KMP(lambda a,b: gaussian_block(a,b,kh,3),3,
                    lamda=KMP_KW['lamda'],lamda2=KMP_KW['lamda2']).fit(ref,with_var=True)
        print(f'[resume] {key}',flush=True)
    else:
        model, info = fit_reactive_kmp(tr_demos, fn, lambda d:d[:3], with_var=True,
            **{**KMP_KW, 'ref_builder':partial(input_sorted_gmr_reference,
                                             relative_regularization=policy=='B')})
        kh = info['kh']; ref = model.ref
        path.parent.mkdir(parents=True,exist_ok=True)
        tmp = path.with_suffix('.tmp')
        with tmp.open('wb') as stream:
            np.savez_compressed(stream,signature=signature,kh=kh,
                s=np.array([r['s'] for r in ref]),mu=np.array([r['mu'] for r in ref]),
                sigma=np.array([r['sigma'] for r in ref]))
        tmp.replace(path)
        print(f'[fit] {key}: {time.monotonic()-start:.1f}s; saved',flush=True)
    return model


class Predictions:
    """Memoize raw full-covariance predictions shared by existing scorers."""
    def __init__(self, model):
        self.model=model; self.values={}
    def predict_mean_var(self, q):
        key=np.asarray(q,dtype=float).tobytes()
        if key not in self.values:
            mu,cov=self.model.predict_mean_var(q)
            if not np.all(np.isfinite(mu)) or not np.all(np.isfinite(cov)):
                raise RuntimeError('Nonfinite model prediction')
            self.values[key]=(mu,cov)
        return self.values[key]
    def predict_mean(self,q):
        return self.predict_mean_var(q)[0]
    def save(self,path):
        path.parent.mkdir(parents=True,exist_ok=True)
        tmp=path.with_suffix('.tmp')
        with tmp.open('wb') as f:
            np.savez_compressed(f,q=np.array([np.frombuffer(k,dtype=float) for k in self.values]),
                mean=np.array([v[0] for v in self.values.values()]),
                cov=np.array([v[1] for v in self.values.values()]))
        tmp.replace(path)


def score(model,args,tr,te,r_bar,refs,subj,key):
    pred=Predictions(model)
    legacy=L._fold(*args,tr,te,r_bar,refs,subj,fitted_model=pred)
    current=F._score_fold(*args,tr,te,r_bar,refs,fitted_model=pred)
    means=[]; truth=[]
    for i in te:
        q=in_sep_close(args[2][i])[:,-1]
        # Gate over the complete contact-inclusive sequence, not at one point.
        d=args[2][i]; f=args[3][i]
        raw=np.array([pred.predict_mean(v) for v in in_sep_close(d).T]).T
        closing=np.append(f['closing_mps'],f['closing_mps'][-1])
        gated=L.apply_variant(raw,closing,'gate',L.GATE_C)
        means.append(gated[:,-1]); truth.append(d[:3,-1])
    means=np.array(means); truth=np.array(truth)
    slopes={}
    for j,axis in enumerate(('reach','lateral','vert')):
        slopes[axis]=dict(slope=float(np.polyfit(truth[:,j],means[:,j],1)[0]),
            r=float(np.corrcoef(truth[:,j],means[:,j])[0,1]),
            bias_mm=float(np.mean(means[:,j]-truth[:,j])*1000),
            model_sd_mm=float(means[:,j].std()*1000),demo_sd_mm=float(truth[:,j].std()*1000))
    pred.save(ROOT/'predictions'/(key+'.npz'))
    return dict(legacy=legacy,current=current,adaptability=slopes)


def main():
    if '.partial' not in str(OUT):
        raise RuntimeError('Use d3_recut_rerun; direct runs are forbidden')
    args,subj,r_bar=load_corpus(); meta=args[4]
    pools=sets(meta); trpool=set(pools['train']); tepool=set(pools['score'])
    splits={s:dict(train=[int(i) for i in np.where(subj!=s)[0] if i in trpool],
                   test=[int(i) for i in np.where(subj==s)[0] if i in tepool and meta[i]['cell']!='A'])
            for s in subjects()}
    manifest=dict(numpy=np.__version__,scipy=scipy.__version__,splits=splits,
        take_keys=[[m['subject'],int(m['segment_idx'])] for m in meta],
        policies={'A':'absolute reference','B':'relative reference'},
        mean_tolerance_mm=MEAN_ATOL_MM,cov_atol=COV_ATOL,cov_rtol=COV_RTOL,
        order_seeds=[F.SEED+i for i in range(F.N_SHUFFLE)],
        decision='7/8 slopes closer to 1, aggregate improvement; then full accuracy/uncertainty/curve guards')
    signature=fingerprint(args,manifest); manifest['signature']=signature
    protocol=ROOT/'protocol.json'
    if protocol.exists() and json.loads(protocol.read_text())!=manifest:
        raise RuntimeError('Protocol changed: retain old caches and use a new versioned directory')
    atomic_json(protocol,manifest)
    refs={s:np.asarray(v,float) for s,v in offset_run()['reference_mm'].items()}
    old=json.load(open('notes/d3/loso_n8_recut.json'))['arms']['invariant']['folds']
    result=dict(status='in_progress',signature=signature,folds={},gates={})
    models={}
    # Baseline first across all folds. No candidate inference before reproduction.
    for arm in ('A','B'):
        for s,split in splits.items():
            tr,te=split['train'],split['test']; key=f'{s}_{arm}'
            model=fit_cached([args[0][i] for i in tr],arm,key,signature)
            models[(s,arm)]=model
            cache=ROOT/'scores'/(key+'.json')
            if cache.exists():
                row=json.loads(cache.read_text())
                if row['signature']!=signature: raise RuntimeError('Stale score cache')
                row=row['result']
            else:
                row=score(model,args,tr,te,r_bar,refs,subj,key)
                atomic_json(cache,dict(signature=signature,result=row))
            result['folds'].setdefault(s,{})[arm]=row
            if arm=='A':
                for k in ('rmse_approach_mm','frac_err_approach'):
                    np.testing.assert_allclose(row['legacy']['windowed']['kmp_gated'][k],
                        old[s]['windowed']['kmp_gated'][k],rtol=0,atol=1e-8)
                np.testing.assert_allclose(row['legacy']['cov_median'],old[s]['cov_median'],rtol=1e-8,atol=1e-10)
                assert [list(k) for k in row['legacy']['take_keys']]==old[s]['take_keys']
                assert row['legacy']['n_train']==old[s]['n_train']
            else:
                a=models[(s,'A')]
                np.testing.assert_array_equal(np.array([r['s'] for r in a.ref]),np.array([r['s'] for r in model.ref]))
                assert row['legacy']['support_dist_median']==result['folds'][s]['A']['legacy']['support_dist_median']
            atomic_json(ROOT/'progress.json',result)
            print(f'[score] {s} {arm} RMSE={row["legacy"]["windowed"]["kmp_gated"]["rmse_approach_mm"]:.4f}',flush=True)
    result['gates']['baseline_reproduction']=True
    # Uniform scale gate and each arm's own five-draw order floor.
    for s,split in splits.items():
        tr,te=split['train'],split['test']
        scaled=fit_cached([args[0][i] for i in tr],'B',s+'_B_x4',signature,scale=4.)
        b=models[(s,'B')]
        with np.load(ROOT/'predictions'/(s+'_B.npz')) as z:
            queries=z['q']; means=z['mean']; cov=z['cov']
        for q,mu,sg in zip(queries,means,cov):
            m,c=scaled.predict_mean_var(q*4)
            np.testing.assert_allclose(m*1000,mu*1000,atol=MEAN_ATOL_MM,rtol=0)
            np.testing.assert_allclose(c,sg,atol=COV_ATOL,rtol=COV_RTOL)
        result['gates'][s+'_x4']=True
        for arm in ('A','B'):
            floor_rows=[]
            for seed in manifest['order_seeds']:
                order=list(tr); np.random.default_rng(seed).shuffle(order)
                key=f'{s}_{arm}_order{seed}'
                model=fit_cached([args[0][i] for i in order],arm,key,signature)
                cache=ROOT/'scores'/(key+'.json')
                if cache.exists():
                    stored=json.loads(cache.read_text())
                    if stored['signature']!=signature: raise RuntimeError('Stale floor cache')
                    row=stored['result']
                else:
                    row=score(model,args,order,te,r_bar,refs,subj,key)
                    atomic_json(cache,dict(signature=signature,result=row))
                floor_rows.append(row)
            result['folds'][s][arm]['order_draws']=floor_rows
        atomic_json(ROOT/'progress.json',result)
    better=[]
    for s,rows in result['folds'].items():
        a=rows['A']['adaptability']['lateral']['slope']; b=rows['B']['adaptability']['lateral']['slope']
        better.append(abs(b-1)<abs(a-1))
    result['lateral_subjects_closer_to_identity']=sum(better)
    result['status']='paired_LOSO_and_order_floors_complete; adoption undecided'
    atomic_json(OUT,result)
    return 0
