from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
import experiments.d3_lateral_kernel as m
rng=np.random.default_rng(7)
data=[rng.normal(size=(7,8)) for _ in range(3)]
calls=[]
fail=[True]
def fit(tr,*args,**kw):
    calls.append(1)
    if fail[0] and len(calls)==3:
        raise InterruptedError('simulated interruption')
    mean=np.hstack(tr)[:3].mean(axis=1)
    class Model:
        def predict_mean(self,q): return mean
    return Model(),{}
with TemporaryDirectory() as td, patch.multiple(m,
        OUT=Path(td)/'result.json', load_d3=lambda s:(data,[None]*3),
        featurize_take=lambda d,meta:d, demo16=lambda d:d,
        subsample_hold=lambda d:(np.arange(8),), BASE_FN=lambda d:d[3:7],
        _ref_builder=lambda:(lambda:None), fit_reactive_kmp=fit):
    try: m.run_subject('synthetic',True)
    except InterruptedError: pass
    else: raise AssertionError('Expected interruption')
    fail[0]=False
    result=m.run_subject('synthetic',True)
    assert len(calls)==7, len(calls) # 6 completed fits plus one interrupted
    assert result['_gate_delta_mm']==0
    again=m.run_subject('synthetic',True)
    assert len(calls)==7 # all predictions restored, no fitting
    assert result==again
print('PASS: interrupted run resumes missing fits only; full cache reproduces gate and metrics')
