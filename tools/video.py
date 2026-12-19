"""The 24 pencils in one live video frame (materials/video-1.png): what each button marks."""
from bench import *
CAPS = {709:(735,403),775:(738,442),711:(795,488),730:(665,526),754:(775,566),723:(680,609),720:(790,656),778:(760,781),764:(785,833),710:(750,907),734:(685,953),701:(715,1008),
        705:(770,1051),770:(820,1092),725:(680,1146),739:(835,1206),740:(795,1295),748:(785,1345),751:(725,1400),779:(780,1443),744:(795,1552),765:(865,1636),721:(630,1697),743:(610,1755)}
def frame():
    a = np.asarray(Image.open(os.path.join(ROOT, 'materials/video-1.png')).convert('RGB')); return {i: np.median(a[y-7:y+8, x-9:x+10].reshape(-1, 3), 0) / 255 for i, (x, y) in CAPS.items()}
if __name__ == '__main__':
    P = build(); c = frame(); X = np.array(list(c.values())); items = [(0, TRUTH[i]) for i in c]
    S = {m: score(P, X, m) for m in FAM}
    for n, (i, v) in enumerate(c.items()):
        p = lookup(P, v); o = p.argsort()[::-1][:3]
        print(i, '%-12s' % TRUTH[i], (v * 255).astype(int), 'reads', ' '.join('%s %.2f' % (CLASSES[k], p[k]) for k in o), '| marked by', ' '.join('%s%s' % (m, '' if S[m][n] > .4 else '(broad)') for m in FAM if S[m][n] > .28) or '-')
    for m in FAM: print('   %-7s middle %s | broad %s' % (m, tally(S[m] > .4, items, m), tally(S[m] > .28, items, m)))
    a = np.asarray(Image.open(os.path.join(ROOT, 'materials/video-1.png')).convert('RGB')) / 255
    paper = np.concatenate([a[y0:y1:6, x0:x1:6].reshape(-1, 3) for x0, x1, y0, y1 in ((200,600,720,760), (900,1020,400,1150), (920,1000,1250,1560), (100,700,1465,1490), (100,280,1760,1860))])
    print('   white paper marked by', {m: '%.0f%%' % (100 * (score(P, paper, m) > .4).mean()) for m in FAM if m != 'gray'})
    print('   old red', tally([old(x, 'red') > .5 for x in X], items, 'red'), [i for i, x in c.items() if old(x, 'red') > .5], '| old green', tally([old(x, 'green') > .5 for x in X], items, 'green'), [i for i, x in c.items() if old(x, 'green') > .5])
