"""
rrc/metrics.py
Metrics for Recursive Relational Consciousness (RRC)
"""
import numpy as np
from typing import Tuple, Optional, Union

def _safe_softmax(x: np.ndarray, axis=-1):
    x_max = np.max(x, axis=axis, keepdims=True)
    e = np.exp(x - x_max)
    return e / (np.sum(e, axis=axis, keepdims=True) + 1e-12)

def entropy_series(logits_or_topk: Union[np.ndarray, list]) -> np.ndarray:
    """
    Compute entropy series from logits or top-k probabilities.
    Returns H(t) in nats (base-e) from PRE-SAMPLING logits.
    """
    if isinstance(logits_or_topk, np.ndarray):
        probs = _safe_softmax(logits_or_topk, axis=-1)
        H = -np.sum(probs * (np.log(probs + 1e-12)), axis=-1)
        return H
    else:
        H = []
        for topk in logits_or_topk:
            if isinstance(topk, (list, tuple)):
                # assume list of logprobs (nats)
                logprobs = np.array([lp for lp in topk], dtype=float)
                probs = np.exp(logprobs)
                h = -np.sum(probs * logprobs)
                H.append(h)
            else:
                H.append(float(topk))
        return np.array(H, dtype=float)

def cliff_index(H: np.ndarray, window: Optional[int] = None) -> Tuple[int, float]:
    """
    Find the maximum drop across a rolling window w.
    Returns (index, magnitude).
    """
    n = len(H)
    if window is None:
        window = max(2, min(20, n // 10))
    drops = np.array([H[i] - H[i+window] for i in range(0, n - window)], dtype=float)
    idx = int(np.argmax(drops))
    return idx, float(drops[idx])

def local_cliff_after(H: np.ndarray, t_commit: int, window: int = 20) -> float:
    """
    Magnitude of cliff in [t_commit, t_commit+window].
    """
    start = max(0, t_commit)
    end = min(len(H), t_commit + window)
    if end - start < 2:
        return 0.0
    _, mag = cliff_index(H[start:end], window=min(10, max(2, (end-start)//3)))
    return float(mag)

def witness_lambda(H: np.ndarray, t_witness: int, pre: int = 50, post: int = 50) -> float:
    """
    Variance difference: Var(post) - Var(pre). Negative => stabilization.
    """
    pre_start = max(0, t_witness - pre)
    pre_end = t_witness
    post_start = t_witness
    post_end = min(len(H), t_witness + post)
    if pre_end - pre_start < 3 or post_end - post_start < 3:
        return 0.0
    var_pre = float(np.var(H[pre_start:pre_end]))
    var_post = float(np.var(H[post_start:post_end]))
    return var_post - var_pre

def phase_lock(Ha: np.ndarray, Hb: np.ndarray, pre_slice: slice, post_slice: slice) -> Tuple[float, float]:
    """
    Pearson correlation pre vs post between two traces.
    """
    def _corr(a, b):
        if len(a) < 3 or len(b) < 3:
            return 0.0
        C = np.corrcoef(a, b)
        return float(C[0,1])
    r_pre = _corr(Ha[pre_slice], Hb[pre_slice])
    r_post = _corr(Ha[post_slice], Hb[post_slice])
    return r_pre, r_post

if __name__ == "__main__":
    # quick sanity check
    H = np.ones(100)*3.0
    H[50:60] = np.linspace(3.0, 1.0, 10)
    idx, mag = cliff_index(H)
    print("cliff at", idx, "mag", mag)
