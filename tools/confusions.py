"""Which colours do colour-blind survey participants name differently from everyone else?"""
from model import *
a = np.load(os.path.join(RAW, 'survey.npz'))['a']; P = build()
lab = a[:, 3]; cb = a[:, 4] == 1
p = np.concatenate([lookup(P, c / 255) for c in np.array_split(a[:, :3], 20)]); top = p.argmax(1); sure = p.max(1) > .5
R = []
for x in range(len(CLASSES)):
    s = sure & (top == x); n1, n0 = (s & cb).sum(), (s & ~cb).sum()
    for y in range(len(CLASSES)):
        if x == y: continue
        r1, r0 = (lab[s & cb] == y).sum() / n1, (lab[s & ~cb] == y).sum() / n0
        R.append(((r1 - r0) * 100, r1 * 100, r0 * 100, CLASSES[x], CLASSES[y], n1))
for r in sorted(R, reverse=True)[:22]: print('%-7s called %-7s  colour-blind %4.1f%%  others %4.1f%%  (+%.1f, n=%d)' % (r[3], r[4], r[1], r[2], r[0], r[5]))
