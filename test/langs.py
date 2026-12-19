"""Every language on every screen, in Chrome and in WebKit (the engine behind every iPhone browser), on a small phone.
The camera is replaced by a drawing, so this does not test a real iPhone camera.  Usage: python3 test/langs.py chromium|webkit"""
import os, subprocess, sys, time
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out'); os.makedirs(out, exist_ok=True); engine = sys.argv[1]
PORT = {'chromium': '8801', 'webkit': '8802'}[engine]
CAM = """(() => { const c = document.createElement('canvas'); c.width = 720; c.height = 1280; const g = c.getContext('2d');
 const draw = () => { g.fillStyle = '#c8cdd8'; g.fillRect(0, 0, 720, 1280); [['#c8202a', 0], ['#23933f', 1], ['#774a26', 2], ['#7b3fb5', 3]].forEach(([k, i]) => { g.fillStyle = k; g.fillRect(120, 180 + i * 190, 480, 150); }); };
 draw(); setInterval(draw, 100); const md = {getUserMedia: async () => c.captureStream(10)}; Object.defineProperty(navigator, 'mediaDevices', {value: md, configurable: true}); })()"""
WIDE = "() => [...document.querySelectorAll('button:not(#use),#use b,h1,h2,p,span,figcaption,#top,#hint')].filter(e => e.offsetParent !== null || getComputedStyle(e).position === 'fixed').filter(e => e.getClientRects().length && (e.scrollWidth > e.clientWidth + 1 && e.clientWidth || e.getBoundingClientRect().right > innerWidth + 1 || e.getBoundingClientRect().left < -1)).map(e => e.textContent.trim().slice(0, 40))"
CLASH = "() => { const a = $('top').getBoundingClientRect(), b = $('customize').getBoundingClientRect(); return a.right > b.left && a.bottom > b.top ? 'labels overlap' : '' }"
srv = subprocess.Popen([sys.executable, '-m', 'http.server', PORT, '-d', os.path.join(here, '../assets')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.webkit.launch() if engine == 'webkit' else p.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader'])
        for loc, want in (('en-US', 'en'), ('ca-ES', 'ca'), ('es-MX', 'es'), ('fr-CA', 'fr'), ('de-DE', 'en')):
            c = b.new_context(viewport={'width': 360, 'height': 640}, locale=loc, device_scale_factor=2); c.add_init_script(CAM); g = c.new_page(); errs = []; g.on('pageerror', lambda e: errs.append(str(e)))
            g.goto('http://localhost:%s/index.html' % PORT); lang = g.evaluate('document.documentElement.lang'); bad = []
            chk = lambda where: bad.extend('%s: %s' % (where, x) for x in g.evaluate(WIDE))
            shot = lambda n: g.screenshot(path='%s/%s-%s-%s.png' % (out, engine, loc[:2], n))
            assert g.evaluate("Object.values(TEXT).every(t => JSON.stringify(Object.keys(t).sort()) === JSON.stringify(Object.keys(TEXT.en).sort()))")
            chk('home'); shot('home'); g.click('#goPick'); chk('pick'); g.click('#pickBack'); g.click('#goTest'); chk('test'); shot('test')
            g.evaluate("look=0; let n=0; while(!$('test').hidden && n++<90) answer(['green-brown','pink-gray','deutan'].includes(now.id) ? -1 : shown.where)"); chk('result'); shot('result'); verdict = g.inner_text('#verdict')
            g.evaluate("chosen=['red','green','brown','violet']"); g.click('#use'); g.wait_for_timeout(1800); seen = []
            for m in ('red', 'green', 'brown', 'violet', 'orange', 'normal'):
                if m == 'orange': g.evaluate("S.buttons=['red','green','brown','orange'];drawModes()")
                g.click('#modes [data-m=%s]' % m); g.wait_for_timeout(1300); seen.append(g.inner_text('#top')); chk(m); o = g.evaluate(CLASH); bad += [m + ': ' + o] if o else []
                if m in ('red', 'normal'): shot(m)
            g.click('#light'); chk('light'); g.click('#light')
            print(engine, loc, '->', lang, 'OK' if lang == want else 'WRONG', '|', verdict, '|', ' / '.join(seen), '| spot:', g.inner_text('#name'), '| too wide:', sorted(set(bad)) or 'none', '| errors:', errs or 'none', flush=True); c.close()
        b.close()
finally: srv.terminate()
