"""Type test: from gray toward each confusion point (CIE 1976 u'v'), how visible is the step for each kind of vision?"""
from pairs import *
CVD['tritan 1.0'] = [[1.255528,-.076749,-.178779],[-.078411,.930809,.147602],[.004733,.691367,.303900]]
CVD['deutan 0.3'] = [[.719974,.385980,-.105954],[.101360,.881030,.017610],[-.007440,.018680,.988760]]  # approx., rows sum to 1
CVD['protan 0.3'] = [[.630323,.465641,-.095964],[.069181,.890046,.040773],[-.006308,-.007724,1.014032]]
XYZ = np.array([[.4123908,.3575843,.1804808],[.2126390,.7151687,.0721923],[.0193308,.1191948,.9505322]]); INV = np.linalg.inv(XYZ)
W = np.array([.19783, .46832]); POINT = {'protan':(.658,.501), 'deutan':(-1.217,.782), 'tritan':(.257,0.)}
def color(uv, Y):
    u, v = uv; return INV @ np.array([Y * 9 * u / (4 * v), Y, Y * (12 - 3 * u - 20 * v) / (4 * v)])
def direction(axis): d = np.array(POINT[axis]) - W; return d / np.linalg.norm(d)
if __name__ == '__main__':
    for Y in (.15, .22, .3):
        print('Y', Y, 'gray', np.round(255 * enc(color(W, Y))).astype(int))
        for ax in POINT:
            for sign in (1, -1):
                # biggest step that stays on screen for all brightnesses used (+-20 % light)
                t = max(t for t in np.arange(0, .2, .001) if all(((c := color(W + sign * t * direction(ax), Y * k)) > -.002).all() and (c < 1.002).all() for k in (.8, 1.25)))
                A, B = color(W, Y), color(W + sign * t * direction(ax), Y); f = lambda m: 100 * np.linalg.norm((lab(A @ m.T) - lab(B @ m.T))[1:])
                print('  %-7s %+d max step %.3f rgb %s | normal %.1f' % (ax, sign, t, np.round(255 * enc(np.clip(B, 0, 1))).astype(int), f(np.eye(3))), ' '.join('%s %.1f' % (k, f(np.array(m))) for k, m in sorted(CVD.items())))
