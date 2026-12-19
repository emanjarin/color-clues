"""Bench: old HSV rule vs the colour-name model, on the pencil photos and on standard chart colours under simulated light."""
import json, glob, colorsys
from PIL import Image
from model import *
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
enc = lambda x: np.where(x <= .0031308, 12.92 * x, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
# Named by a volunteer with normal color vision. 775 was called dark green; teal is also accepted.
TRUTH = {739:'brown|gray',709:'black',754:'pink',723:'red',748:'blue',705:'gray',764:'violet',779:'green',744:'blue',721:'yellow',775:'green|teal',770:'green|lime',711:'yellow',734:'brown',751:'pink',720:'orange',778:'olive|green',725:'red',730:'brown',710:'yellow',701:'white',765:'violet',743:'blue',740:'blue'}
CHART = {'foliage':((87,108,67),'green|olive'),'bluish green':((103,189,170),'teal|green'),'orange':((214,126,44),'orange'),'purplish blue':((80,91,166),'blue|violet'),'moderate red':((193,90,99),'red|pink'),'purple':((94,60,108),'violet'),'yellow green':((157,188,64),'lime|green'),'blue':((56,61,150),'blue|violet'),'green':((70,148,73),'green'),'red':((175,54,60),'red'),'yellow':((231,199,31),'yellow'),'magenta':((187,86,149),'pink|violet'),'cyan':((8,133,161),'teal|blue'),'neutral':((122,122,121),'gray'),'dark skin':((115,82,68),'brown'),'light skin':((194,150,130),'beige|pink|brown'),'olive':((107,112,50),'olive|green'),'army':((75,83,50),'olive|green'),'sage':((140,160,125),'green'),'pine':((35,62,48),'green'),'lime':((195,225,60),'lime'),'brown':((110,75,45),'brown'),'pale pink':((225,185,190),'pink')}
def old(c, m, tol=.5):
    ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
    h, s, v = colorsys.rgb_to_hsv(*c); d = h * 360
    dist, w = (min(d, 360 - d), 6 + tol * 22) if m == 'red' else (abs(d - 128), 30 + tol * 24)
    sm = .55 - tol * .3
    return (1 - ss(w, w + 6, dist)) * ss(sm, sm + .1, s) * ss(.1, .2, v)
def ok(m, t):
    """1 must be found, 0 must not, None ambiguous"""
    t = t.split('|'); n = sum(k in FAM[m] for k in t); return 1 if n == len(t) else (0 if n == 0 else None)
def gains():
    G = {k: [] for k in ('none', 'gray-world', 'shades p=6', 'white pencil')}; G['half gray-world'] = []
    caps = json.load(open(os.path.join(ROOT, 'test/data/pencils.json')))
    for n, f in enumerate(sorted(f for f in glob.glob(os.path.join(ROOT, 'materials/*.jpg')) if not os.path.basename(f).startswith('502-'))):
        im = Image.open(f).convert('RGB'); im.thumbnail((256, 256)); x = lin(np.asarray(im) / 255).reshape(-1, 3)
        x = x[(x.max(1) < .97)]
        gw = x.mean(0); sg = (x ** 6).mean(0) ** (1 / 6); w = lin(np.array(caps['701'][n]) / 255)
        norm = lambda e: e.mean() / e
        G['none'].append(np.ones(3)); G['gray-world'].append(norm(gw)); G['shades p=6'].append(norm(sg)); G['white pencil'].append(norm(w)); G['half gray-world'].append(norm(gw) ** .5)
    return G, caps
def tally(hit, items, m):
    T = [(h, ok(m, t)) for h, (_, t) in zip(hit, items)]
    return '%d/%d found, %d/%d false' % (sum(h for h, o in T if o == 1), sum(o == 1 for _, o in T), sum(h for h, o in T if o == 0), sum(o == 0 for _, o in T))
if __name__ == '__main__':
    P = build(); G, caps = gains(); cast = lambda c, g: np.clip(enc(np.clip(lin(np.array(c) / 255) * g, 0, 1)), 0, 1)
    top = lambda c: CLASSES[int(lookup(P, np.array(c)).argmax())]
    sets = {'pencils, ' + k: [(cast(c, gs[n]), TRUTH[int(i)]) for i, cs in caps.items() for n, c in enumerate(cs)] for k, gs in G.items()}
    for l, g in {'neutral':(1,1,1),'warm':(1.25,1,.65),'cool':(.82,1,1.25),'dim':(.35,.35,.35)}.items(): sets['chart, ' + l] = [(cast(c, g), t) for c, t in CHART.values()]
    for k, items in sets.items():
        print('%-26s names right %.0f%%' % (k, 100 * np.mean([top(c) in t.split('|') for c, t in items])))
        for m in ('red', 'green'): print('    %-6s old: %s' % (m, tally([old(c, m) > .5 for c, _ in items], items, m)), *(' | %s: %s' % (s, tally(score(P, np.array([c for c, _ in items]), m) > th, items, m)) for s, th in THRESHOLD.items()))
    print('\nAll buttons, middle of the slider, pencils without correction')
    items = sets['pencils, none']
    for m in FAM: print('    %-7s' % m, tally(score(P, np.array([c for c, _ in items]), m) > THRESHOLD['middle'], items, m))
    print()
    for i, cs in caps.items(): print(i, '%-18s' % TRUTH[int(i)], ' '.join('%-7s' % top(np.array(c) / 255) for c in cs))
