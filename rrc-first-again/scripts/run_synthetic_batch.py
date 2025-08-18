import numpy as np, pandas as pd
from rrc.metrics import cliff_index, local_cliff_after, witness_lambda
import os
os.makedirs('outputs', exist_ok=True)
np.random.seed(42)
rows = []
for seed in range(50):
    np.random.seed(seed)
    n=500
    H = np.zeros(n)
    H[:250] = 4.0 + 0.3*np.random.randn(250)
    H[250:270] = np.linspace(4.0, 1.6, 20)
    H[270:] = 1.6 + 0.15*np.random.randn(n-270)
    # witness
    t_w = 350
    H[t_w:] = 1.6 + 0.07*np.random.randn(n-t_w)
    idx, mag = cliff_index(H)
    local = local_cliff_after(H, 250, window=30)
    lam = witness_lambda(H, t_w, pre=50, post=50)
    rows.append(dict(seed=seed, global_cliff=mag, local_cliff=local, witness_lambda=lam))
df = pd.DataFrame(rows)
df.to_csv('outputs/batch_summary.csv', index=False)
print(df.describe())
