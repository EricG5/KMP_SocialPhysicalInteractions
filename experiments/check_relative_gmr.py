"""Synthetic scale-equivariance regression check (no corpus required).

Run with ROS environment sourced: python3 -m experiments.check_relative_gmr.
"""
import numpy as np
from experiments.d3_ref_construction import input_sorted_gmr_reference
rng = np.random.default_rng(31)
demos=[]
for i in range(5):
    x=rng.normal(size=(4,120))*np.array([.2,.02,.1,.04])[:,None]
    y=np.array([[.2,.5,0,0],[0,.8,.2,0],[0,0,.6,.1]])@x+rng.normal(0,.002,(3,120))
    demos.append(np.vstack([x,y]))
def fit(w, relative=True):
    return input_sorted_gmr_reference(demos,lambda d:d[:4]*w[:,None],lambda d:d[4:],n_states=3,n_ref=20,relative_regularization=relative)[0]
a=fit(np.ones(4))
for w in [np.full(4,4.),np.array([.1,50.,3.,7.])]:
    b=fit(w)
    for u,v in zip(a,b):
        np.testing.assert_allclose(u['mu'],v['mu'],atol=1e-11,rtol=0)
        np.testing.assert_allclose(u['sigma'],v['sigma'],atol=1e-12,rtol=0)
legacy=fit(np.ones(4),False)
assert max(np.max(np.abs(u['mu']-v['mu'])) for u,v in zip(a,legacy))>1e-5
print('PASS: uniform and anisotropic reference mean/covariance invariance; legacy differs')

# Relative regularization also transforms output means/covariances correctly.
y_scale = np.array([2., .25, 10.])
b = input_sorted_gmr_reference(
    demos, lambda d: d[:4], lambda d: d[4:] * y_scale[:, None],
    n_states=3, n_ref=20, relative_regularization=True)[0]
for u, v in zip(a, b):
    np.testing.assert_allclose(u['mu'], v['mu'] / y_scale, atol=1e-11, rtol=0)
    np.testing.assert_allclose(u['sigma'], v['sigma'] / np.outer(y_scale, y_scale),
                               atol=1e-12, rtol=0)
from kmp_core.gmm_gmr import training_variance
try:
    training_variance(np.ones((3, 10)))
except ValueError:
    pass
else:
    raise AssertionError('Constant-axis relative scale must be rejected')
print('PASS: output-unit equivariance and explicit constant-axis rejection')
