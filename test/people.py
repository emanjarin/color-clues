"""Simulated people take the whole mix-up test in the real page, many times each. Checks type, strength and reliability messages.
Usage: python3 test/people.py [runs] [only names containing this]; several can run at once."""
import json, os, subprocess, sys, time, collections
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out'); sys.path.insert(0, os.path.join(here, '../tools'))
from playwright.sync_api import sync_playwright
from axes import CVD
RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 40; ONLY = sys.argv[2] if len(sys.argv) > 2 else ''; PORT = str(20000 + os.getpid() % 20000)
TAKE = """([m, how, runs]) => { look = 0; const g = () => Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(6.2832 * Math.random()), res = [];
 const see = s => { const l = s.match(/\\d+/g).map(x => lin(x / 255)), r = m.map(w => Math.max(0, w[0] * l[0] + w[1] * l[1] + w[2] * l[2])),
   a = Math.cbrt(.4122214708*r[0]+.5363325363*r[1]+.0514459929*r[2]), b = Math.cbrt(.2119034982*r[0]+.6806995451*r[1]+.1073969566*r[2]), c = Math.cbrt(.0883024619*r[0]+.2817188376*r[1]+.6299787005*r[2]);
   return [.2104542553*a+.7936177850*b-.0040720468*c, 1.9779984951*a-2.4285922050*b+.4505937099*c + g()*.004, .0259040371*a+.7827717662*b-.8086757660*c + g()*.004]; };
 const med = a => [...a].sort((x, y) => x - y)[4];
 for (let k = 0; k < runs; k++) { startTest(); let n = 0;
  while (!$('test').hidden && n++ < 90) {
   if (how === 'cant') { answer(-1); continue; } if (how === 'random') { answer(Math.floor(Math.random() * 9)); continue; } if (how === 'corner') { answer(0); continue; }
   const x = shown.tiles.map(see), c = [0, 1, 2].map(j => med(x.map(t => t[j]))), L = x.map(t => t[0]).sort((p, q) => p - q), half = (L[7] - L[1]) / 2;
   const d = x.map(t => Math.max(Math.hypot(t[1] - c[1], t[2] - c[2]) / .018, Math.abs(t[0] - c[0]) / (half * 1.9))), i = d.indexOf(Math.max(...d)); // color, or brightness far outside the spread
   if (Math.random() < .03) answer(Math.floor(Math.random() * 9)); else answer(d[i] > 1 ? i : Math.random() < .5 ? -1 : Math.floor(Math.random() * 9)); }
  const w = verdict(), z = doubts(); res.push([z.void ? 'VOID' : w.type + (w.strength ? ' ' + w.strength : ''), count, $('yours').textContent, AXES.map(a => axisState(a).b.limit)]); }
 return res; }"""
I = [[1,0,0],[0,1,0],[0,0,1]]
srv = subprocess.Popen([sys.executable, '-m', 'http.server', PORT, '-d', os.path.join(here, '../assets')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 390, 'height': 780}, locale='en-US'); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto('http://localhost:' + PORT + '/index.html')
        for who, m, how in [('normal', I, '')] + [(k, CVD[k], '') for k in sorted(CVD)] + [('only "can\'t tell"', I, 'cant'), ('random taps', I, 'random'), ('same corner', I, 'corner')]:
            if ONLY not in who: continue
            r = pg.evaluate(TAKE, [m, how, RUNS]); q = sorted(x[1] for x in r); md = lambda i: sorted(x[3][i] for x in r)[len(r)//2]
            print('%-18s %s | screens %d-%d | limits %s | %s' % (who, dict(collections.Counter(x[0] for x in r).most_common()), q[0], q[-1], ' '.join('%.3f' % md(i) for i in range(3)), collections.Counter(x[2] for x in r).most_common(2)), flush=True)
            if who in ('deutan 1.0', 'normal', 'random taps'): pg.locator('#reveal .body').evaluate('e=>e.scrollTop=0'); pg.screenshot(path='%s/res-%s.png' % (out, who.split()[0])); 
            if who == 'deutan 1.0': pg.locator('#reveal .body').evaluate('e=>e.scrollTop=520'); pg.screenshot(path=out + '/res-deutan2.png')
        print('errors', errs); b.close()
finally: srv.terminate()
