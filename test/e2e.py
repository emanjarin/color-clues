"""End-to-end check in Chrome with a photo as the camera, and simulated people taking the mix-up test.
Needs: pip install playwright numpy; ffmpeg.  Usage: python3 test/e2e.py ui photo.jpg | cam photo.jpg   (safe to run several at once)   Output: test/out/"""
import os, re, sys, subprocess, time
import numpy as np
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out'); os.makedirs(out, exist_ok=True)
sys.path.insert(0, os.path.join(here, '..', 'tools'))
from pairs import CVD, lin, lab
PORT = str(20000 + os.getpid() % 20000); URL = 'http://localhost:%s/index.html' % PORT
def photo_is_tall(f):
    from PIL import Image
    w, h = Image.open(f).size; return h > w
def feed(photo):
    y = os.path.join(out, 'cam%d.y4m' % os.getpid())
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-loop', '1', '-i', photo, '-t', '1', '-r', '5', '-vf', 'scale=720:-2' if photo.endswith('.png') else 'crop=iw*.5:ih:iw*.5:0,scale=720:-2' if photo_is_tall(photo) else 'crop=iw:ih*.5:0:ih*.02,transpose=1,scale=720:-2', '-pix_fmt', 'yuv420p', y], check=True)
    return y
def launch(p, y):
    b = p.chromium.launch(channel='chrome', args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-video-capture=' + y, '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 390, 'height': 780}, locale='en-US'); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e))); pg.on('console', lambda m: m.type in ('error', 'warning') and pg.errs.append(m.text))
    return b, pg
def take_test(pg, m, limit=.021):
    """A simulated person: sees the tiles through matrix m, taps the odd one if its color stands out enough."""
    m = np.array(m); n = 0
    while pg.locator('#test').is_visible():
        t = pg.eval_on_selector_all('#tiles button', 'e=>e.map(x=>x.style.background)')
        x = np.array([[int(v) for v in re.findall(r'\d+', s)] for s in t]) / 255
        ab = lab(lin(x) @ m.T)[:, 1:]; d = np.linalg.norm(ab - np.median(ab, 0), axis=1)
        if d.max() > limit: pg.locator('#tiles button').nth(int(d.argmax())).click()
        else: pg.click('#cant')
        n += 1
    return n
with sync_playwright() as p:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', PORT, '-d', os.path.join(here, '..', 'assets')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        what, photo = sys.argv[1:3]; tag = os.path.splitext(os.path.basename(photo))[0][-18:]
        b, pg = launch(p, feed(photo)); pg.goto(URL)
        if what == 'ui':
            pg.screenshot(path=out + '/1-home.png')
            for who, m in dict({'normal': np.eye(3)}, **CVD).items():
                pg.evaluate('localStorage.clear()'); pg.reload(); pg.click('#goTest')
                if who == 'normal': pg.wait_for_timeout(100); pg.click('#cant'); print('too quick ->', pg.inner_text('#tip'), '| counted:', pg.evaluate('count')); pg.screenshot(path=out + '/2-test.png')
                pg.evaluate('look=0')
                n = take_test(pg, m)
                seen = pg.locator('#reveal').is_visible()
                print('%-11s %d screens |' % (who, n), '%s | missed %s | buttons %s' % (pg.inner_text('#verdict'), pg.eval_on_selector_all('#grids figcaption', 'e=>e.map(x=>x.firstChild.textContent)'), pg.inner_text('#yours')) if seen else pg.inner_text('#pickTitle'))
                if who == 'deutan 1.0': pg.screenshot(path=out + '/3-result.png')
            pg.click('#use'); pg.wait_for_timeout(1500); pg.screenshot(path=out + '/4-custom.png')
            pg.reload(); pg.wait_for_timeout(1000); print('kept after reload:', pg.eval_on_selector_all('#modes button', 'e=>e.map(x=>x.textContent)'), '| opens on camera:', not pg.locator('#home').is_visible())
            pg.click('#customize'); pg.click('#reset'); print('after reset:', pg.eval_on_selector_all('#modes button', 'e=>e.map(x=>x.textContent)'))
            pg.click('#customize'); print('back button:', pg.evaluate('[appBack(),appBack()]'))
            pg.click('#c', position={'x': 190, 'y': 300}); print('paused:', pg.locator('#paused').is_visible())
        else:
            pg.evaluate("localStorage.setItem('colorclues',JSON.stringify({buttons:['red','green','violet','brown'],seen:true}))"); pg.reload(); pg.wait_for_timeout(2000)
            for m, t in (('red', 50), ('green', 50), ('violet', 50), ('brown', 50), ('normal', 50)):
                pg.evaluate("t=>{document.getElementById('tol').value=t;document.getElementById('tol').oninput()}", t)
                pg.click('#modes [data-m=%s]' % m); pg.wait_for_timeout(1600); m == 'normal' and print('name:', pg.inner_text('#name'), pg.inner_text('#maybe')); pg.screenshot(path='%s/%s-%s%d.png' % (out, tag, m, t)); print(tag, m, '->', pg.inner_text('#top'))
        print(tag, 'errors:', [e for e in pg.errs if 'ReadPixels' not in e]); b.close()
    finally: srv.terminate()
