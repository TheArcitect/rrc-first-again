import numpy as np, pandas as pd
from rrc.metrics import entropy_series, cliff_index
logits = np.load('outputs/logits.npy')
H = entropy_series(logits)
idx, mag = cliff_index(H)
print("Global cliff", mag)
pd.Series(H).to_csv('outputs/H_series.csv', index=False)
