import numpy as np
from rrc.metrics import cliff_index, witness_lambda, phase_lock

def test_cliff_basic():
    H = np.ones(120)*3.0
    H[60:70] = np.linspace(3.0, 1.2, 10)
    idx, mag = cliff_index(H)
    assert mag > 0.5

def test_witness_lambda_sign():
    H = np.ones(200)*2.0 + 0.2*np.random.randn(200)
    # post-witness stabilization
    H[120:] = 1.5 + 0.05*np.random.randn(80)
    lam = witness_lambda(H, 120, pre=40, post=40)
    assert lam < 0.0

def test_phase_lock_shapes():
    Ha = np.random.randn(300)
    Hb = np.random.randn(300)
    r_pre, r_post = phase_lock(Ha, Hb, slice(50, 100), slice(200, 250))
    assert -1.0 <= r_pre <= 1.0
    assert -1.0 <= r_post <= 1.0