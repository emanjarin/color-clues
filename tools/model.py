"""Colour-name model: P(class | sRGB) on an N^3 grid, learned from the survey (normal-vision answers)."""
import os, sys, numpy as np
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from survey import CLASSES, RAW, ROOT
N = 32
IX = {c: i for i, c in enumerate(CLASSES)}
def counts(a, n=N, sigma=1.0):
    q = np.round(a[:, :3] / 255 * (n - 1)).astype(int)
    H = np.zeros((len(CLASSES), n, n, n))
    np.add.at(H, (a[:, 3], q[:, 0], q[:, 1], q[:, 2]), 1)
    return np.stack([gaussian_filter(h, sigma, mode='nearest') for h in H])
def build(sigma=1.0):
    a = np.load(os.path.join(RAW, 'survey.npz'))['a']
    H = counts(a[a[:, 4] == 0], sigma=sigma)
    return H / (H.sum(0) + 1e-9)
def lookup(P, rgb):
    """rgb in 0..1, shape (...,3) -> (...,classes), trilinear."""
    n = P.shape[1]; x = np.clip(np.asarray(rgb, float), 0, 1) * (n - 1)
    i = np.minimum(x.astype(int), n - 2); f = x - i; out = 0
    for d in np.ndindex(2, 2, 2):
        w = np.prod([f[..., k] if d[k] else 1 - f[..., k] for k in range(3)], axis=0)
        out = out + w[..., None] * np.moveaxis(P[:, i[..., 0] + d[0], i[..., 1] + d[1], i[..., 2] + d[2]], 0, -1)
    return out
# --- Scoring, kept identical to assets/app.js ---
FAM = {k: [k] for k in CLASSES[:12]}; FAM['green'] = ['green', 'lime', 'olive']
THRESHOLD = {'strict': .7, 'middle': .4, 'broad': .28}
RIVAL = {('green', 'teal'): .5, ('red', 'pink'): .7, ('lime', 'green'): .5, ('olive', 'green'): .5, ('olive', 'gray'): .3, ('violet', 'pink'): 1.5, ('violet', 'blue'): .5, ('blue', 'violet'): 2, ('violet', 'gray'): 1.5, ('violet', 'white'): 1.5, ('blue', 'gray'): 1.5, ('blue', 'white'): 1.5, ('brown', 'orange'): 2, ('pink', 'red'): 1.5, ('pink', 'brown'): 1.5}  # (button, rival) -> weight; gray counts 0.6 against everything
def score(P, rgb, key):
    from pairs import lin, lab
    g = np.stack(np.meshgrid(*[np.arange(N) / (N - 1)] * 3, indexing='ij'), -1)
    t = sum(P[IX[k]] for k in FAM[key]); o = np.max([P[i] * RIVAL.get((key, k), .6 if k == 'gray' else 1) for k, i in IX.items() if k not in FAM[key]], 0)
    x = np.clip((np.linalg.norm(lab(lin(g))[..., 1:], axis=-1) - .015) / .015, 0, 1)
    return lookup((t / (t + o + 1e-6) * (x * x * (3 - 2 * x) if key != 'gray' else 1))[None], rgb)[..., 0]
