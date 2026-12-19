"""Real objects beside white paper (materials/502-*.jpg): share of each object that every button marks, per light correction."""
from bench import *
from scipy.ndimage import uniform_filter
# file: (volunteer's order) name, object box, paper box as fractions x0,x1,y0,y1
OBJ = {'502-0':('gray',(.65,.95,.1,.9),(.05,.45,.1,.9)), '502-1':('pink',(.25,.85,.05,.3),(.3,.9,.6,.95)), '502-2':('lime/green',(.64,.97,.24,.5),(.1,.8,.6,.95)),
       '502-3':('olive',(.02,.25,.4,.95),(.6,.95,.1,.6)), '502-4':('brown',(.6,.97,.1,.6),(.05,.3,.3,.9))}
def box(a, b): h, w = a.shape[:2]; return a[int(b[2]*h):int(b[3]*h), int(b[0]*w):int(b[1]*w)].reshape(-1, 3)
if __name__ == '__main__':
    P = build()
    for f, (name, o, w) in OBJ.items():
        im = Image.open(os.path.join(ROOT, 'materials', f + '.jpg')).convert('RGB'); im.thumbnail((640, 640)); a = uniform_filter(np.asarray(im) / 255., (3, 3, 1)); l = lin(a)
        x = l.reshape(-1, 3); x = x[x.max(1) < .97]; pw = box(l, w).mean(0); norm = lambda e: e.mean() / e
        print('%s %-10s object sRGB %s  paper sRGB %s' % (f, name, (box(a, o).mean(0) * 255).astype(int), (box(a, w).mean(0) * 255).astype(int)))
        for k, g in {'none': np.ones(3), 'shades p=6': norm((x ** 6).mean(0) ** (1/6)), 'white paper': norm(pw), 'half white': norm(pw) ** .5}.items():
            r = []
            for what, bx in (('object', o), ('paper', w)):
                c = np.clip(enc(box(l, bx)[::7] * g), 0, 1); m = {b: (score(P, c, b) > THRESHOLD['middle']).mean() for b in FAM}
                r.append(what + ' ' + (' '.join('%s %.0f%%' % (b, 100 * v) for b, v in sorted(m.items(), key=lambda z: -z[1]) if v > .03) or '-'))
            print('    %-12s %s' % (k, '  |  '.join(r)))
