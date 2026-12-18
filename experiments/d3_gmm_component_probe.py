"""Exploratory light component-count probe, frozen before running 2026-09-08.
P2 (historically clean first-fit subject) and P8 (prior alignment failure case).
Eight evenly spaced eligible bump take IDs per person, leave-one-take-out;
all other admitted within-person training takes retained. Components 2,4,8,12.
Absolute regularization, kernel/ridge/reference count and gate held fixed.
Duplicate shipped/default eight-state fit must reproduce the explicit-eight arm
on every selected take at 1e-9 mm raw prediction tolerance. 80 fits maximum.
Scores describe collected normal bumps, not deliberate lateral retargeting.
No hyperparameter selection/adoption, cross-user claim or hypothesis test.
"""
import json
from pathlib import Path
import time
import numpy as np
from scipy.spatial.transform import Rotation
import eval.d1_metrics as M
import eval.d1_arrival as A
from experiments.dataset_d3 import load_d3
from experiments.features_d2 import featurize_take, subsample_hold
from experiments.d2_kmp import demo16, in_sep_close, KMP_KW
from experiments.d3_admission import sets
from experiments.d3_ref_construction import input_sorted_gmr_reference
from experiments.d3_loso import apply_variant, GATE_C, SUB, to_base
from kmp_core.reactive import fit_reactive_kmp
OUT=Path('notes/d3/gmm_component_probe.json')
SUBJECTS=('D3_P2_Session','D3_P8_Session')
COUNTS=(8,2,4,12)
CHECKPOINT=Path('notes/d3/gmm_component_probe_checkpoint.json')


def atomic(path,value):
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value,indent=1));tmp.replace(path)


def main():
    if '.partial' not in str(OUT): raise RuntimeError('Run through d3_recut_rerun')
    start=time.monotonic()
    result=dict(status='EXPLORATORY LIGHT PROBE; no adoption',
        frozen=dict(subjects=SUBJECTS,components=COUNTS,n_test_per_subject=8,
          selection='evenly spaced eligible bump take IDs; not selected by outcomes',
          training='within subject, admitted training minus current test take',
          fixed='absolute covariance regularization, original kernel/ridge, n_ref=120, runtime gate',
          gate_tolerance_mm=1e-9),per_subject={},raw={})
    for subject in SUBJECTS:
        segs,meta=load_d3(subject)
        feats=[featurize_take(s,m) for s,m in zip(segs,meta)]
        demos=[demo16(f) for f in feats]
        train=[d[:,subsample_hold(f)[0]] for d,f in zip(demos,feats)]
        dc=[demo16(f,m,contact_inclusive=True) for f,m in zip(feats,meta)]
        pool=sets(meta)
        eligible=sorted(i for i in pool['score'] if meta[i]['cell']!='A')
        tests=[eligible[i] for i in np.linspace(0,len(eligible)-1,8).round().astype(int)]
        records={str(k):[] for k in COUNTS};gate=0.
        for i in tests:
            tr=[train[j] for j in sorted(pool['train']) if j!=i]
            q=in_sep_close(demos[i])[:,::SUB]
            qc=in_sep_close(dc[i])[:,-1]
            basekw={**KMP_KW,'ref_builder':input_sorted_gmr_reference}
            baseline,_=fit_reactive_kmp(tr,in_sep_close,lambda d:d[:3],**basekw)
            rawbase=np.column_stack([baseline.predict_mean(x) for x in q.T]+[baseline.predict_mean(qc)])
            for count in COUNTS:
                model,_=fit_reactive_kmp(tr,in_sep_close,lambda d:d[:3],**{**basekw,'n_states':count})
                raw=np.column_stack([model.predict_mean(x) for x in q.T]+[model.predict_mean(qc)])
                if not np.isfinite(raw).all(): raise RuntimeError('Nonfinite predictions')
                if count==8:
                    gate=max(gate,float(np.max(np.abs(raw-rawbase))*1000))
                    if gate>=1e-9: raise RuntimeError(f'Default reproduction failed: {gate}')
                f=feats[i]
                close=np.append(f['closing_mps'][::SUB][:q.shape[1]],f['closing_mps'][-1])
                pred=apply_variant(raw,close,'gate',GATE_C)
                score=M.score(pred[:,:-1],demos[i][:3,::SUB],f['t_rel'][::SUB])
                sc=A.scoring_seg(segs[i],meta[i])
                endpoint=to_base(pred[:,-1:],f['p0'],f['R_base']).reshape(3)
                error=Rotation.from_quat(np.asarray(sc['q_ctrl'])[-1]).inv().apply(endpoint-np.asarray(sc['p_ctrl'])[-1])*1000
                records[str(count)].append(dict(segment_idx=int(meta[i]['segment_idx']),cell=meta[i]['cell'],n_train=len(tr),
                    approach_rmse_mm=float(score['rmse_approach_mm']),
                    lateral_abs_mm=float(abs(error[1])),vertical_abs_mm=float(abs(error[0])),
                    placement_mm=float(np.hypot(error[0],error[1])),
                    predicted_endpoint_mm=(pred[:,-1]*1000).tolist(),demo_endpoint_mm=(dc[i][:3,-1]*1000).tolist()))
            result['raw'][subject]=records
            atomic(CHECKPOINT,result)
            print(f'{subject} take {meta[i]["segment_idx"]}: 4 counts + default control saved',flush=True)
        summary={}
        for k,rr in records.items():
            row={metric:float(np.mean([r[metric] for r in rr])) for metric in ['approach_rmse_mm','lateral_abs_mm','vertical_abs_mm','placement_mm']}
            p=np.array([r['predicted_endpoint_mm'] for r in rr]);d=np.array([r['demo_endpoint_mm'] for r in rr])
            row['slopes']={axis:float(np.polyfit(d[:,j],p[:,j],1)[0]) for j,axis in enumerate(['reach','lateral','vertical'])}
            summary[k]=row
        result['per_subject'][subject]=dict(summary=summary,gate_max_delta_mm=gate,test_ids=[int(meta[i]['segment_idx']) for i in tests])
    result['elapsed_s']=time.monotonic()-start
    result['fit_count']=len(SUBJECTS)*8*(len(COUNTS)+1)
    atomic(OUT,result)
    print(json.dumps(result['per_subject'],indent=1))
    return 0
