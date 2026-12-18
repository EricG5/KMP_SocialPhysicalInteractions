"""Post-hoc descriptive axis decomposition of saved paired predictions; no fits."""
import json
from pathlib import Path
from unittest.mock import patch
import numpy as np
from scipy.spatial.transform import Rotation
import experiments.d3_relative_reference_eval as E
from experiments.dataset_d3 import load_d3
from experiments.d3_loso import apply_variant, GATE_C, to_base, sc_index
from experiments.d3_contact_offset import run as offset_run
from experiments.d2_prop_face import marker_in_prop, landing, eval_instant, FACE_CENTRE, face_margin
from experiments.d2_kmp import in_sep_close
OUT=Path('notes/d3/relative_reference_eval/alignment.json')

def main():
    if '.partial' not in str(OUT): raise RuntimeError('Use re-cut driver')
    with patch.object(E,'load_d3',load_d3): args,subj,_=E.load_corpus()
    root=OUT.parent
    prior=json.loads((root/'paired_recut.json').read_text())
    protocol=json.loads((root/'protocol.json').read_text())
    refs={s:np.asarray(v,float) for s,v in offset_run()['reference_mm'].items()}
    out={}
    for subject,split in protocol['splits'].items():
        arm_results={}
        for arm in 'AB':
            with np.load(root/'predictions'/f'{subject}_{arm}.npz') as z:
                lookup={q.tobytes():mu for q,mu in zip(z['q'],z['mean'])}
            errors=[]; xy_model=[]; xy_demo=[]; onface=[]
            for i in split['test']:
                f=args[3][i]; sc=args[5][i]
                idx=sc_index(len(sc['t']))
                query=in_sep_close(args[2][i])[:,idx]
                raw=np.array([lookup[q.tobytes()] for q in query.T]).T
                closing=np.append(f['closing_mps'],f['closing_mps'][-1])[idx]
                pred=to_base(apply_variant(raw,closing,'gate',GATE_C),f['p0'],f['R_base'])
                if pred.shape[0]==3 and pred.shape[1]!=3: pred=pred.T
                demo=np.asarray(sc['p_ctrl'])[idx]; fist=np.asarray(sc['p_obs'])[idx]; quat=np.asarray(sc['q_ctrl'])[idx]
                errors.append(Rotation.from_quat(quat[-1]).inv().apply(pred[-1]-demo[-1])*1000)
                for points,storage in [(pred,xy_model),(demo,xy_demo)]:
                    xy,gap=landing(marker_in_prop(fist,points,quat),refs[subject])
                    j,_=eval_instant(gap)
                    storage.append(xy[j]-FACE_CENTRE[:2])
                    if storage is xy_model: onface.append(bool(face_margin(xy[j][None])[0]>=0))
            err=np.array(errors); m=np.array(xy_model); d=np.array(xy_demo)
            inside=np.abs(m-d.mean(0))<=2*d.std(0,ddof=1)
            joint=float(inside.all(1).mean()*100)
            np.testing.assert_allclose(joint,prior['folds'][subject][arm]['current']['envelope_pct'],atol=1e-12,rtol=0)
            np.testing.assert_allclose(np.mean(onface)*100,prior['folds'][subject][arm]['current']['on_face_pct'],atol=1e-12,rtol=0)
            arm_results[arm]=dict(joint_pct=joint,on_face_pct=float(np.mean(onface)*100),
              per_axis={axis:dict(envelope_pct=float(inside[:,j].mean()*100),
                 mae_mm=float(np.abs(err[:,j]).mean()),rmse_mm=float(np.sqrt(np.mean(err[:,j]**2))),
                 median_abs_mm=float(np.median(np.abs(err[:,j]))),bias_mm=float(err[:,j].mean()))
                 for j,axis in enumerate(['vertical','lateral'])},
              error_prop_mm=err.tolist(),inside_envelope_axes=inside.tolist())
        out[subject]=arm_results
    summary={arm:{axis:{k:float(np.mean([v[arm]['per_axis'][axis][k] for v in out.values()]))
             for k in next(iter(out.values()))[arm]['per_axis'][axis]}
             for axis in ['vertical','lateral']} for arm in 'AB'}
    OUT.write_text(json.dumps(dict(status='POST-HOC DESCRIPTIVE; saved predictions; no new fits',
       reproduction='joint envelope and on-face reproduce every prior fold',
       note='Envelope marginal coverage at existing eval_instant; absolute errors at contact in demonstrated prop frame. Different quantities/instants, not interchangeable.',
       summary=summary,per_subject=out),indent=1))
    print(json.dumps(summary,indent=1))
    return 0
