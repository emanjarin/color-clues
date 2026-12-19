"""Fix light, end to end: 502-1.jpg (pale pink card on paper that the camera sees as blue) as the camera."""
import os, sys, subprocess, time
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out'); y = os.path.join(out, 'light.y4m')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-loop', '1', '-i', os.path.join(here, '../materials/502-1.jpg'), '-t', '1', '-r', '5', '-vf', 'scale=720:-2', '-pix_fmt', 'yuv420p', y], check=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8793', '-d', os.path.join(here, '../assets')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-video-capture=' + y, '--enable-unsafe-swiftshader'])
        pg = b.new_page(viewport={'width': 390, 'height': 780}, locale='en-US'); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto('http://localhost:8793/index.html')
        pg.evaluate("localStorage.setItem('colorclues',JSON.stringify({buttons:['pink','blue','green'],mode:'pink',tol:50,seen:true}))"); pg.reload(); pg.wait_for_timeout(2000)
        def shots(n):
            for m in ('pink', 'blue'): pg.click('#modes [data-m=%s]' % m); pg.wait_for_timeout(400); pg.screenshot(path='%s/light-%s-%s.png' % (out, n, m))
        shots('off')
        pg.click('#light'); pg.screenshot(path=out + '/light-hint.png'); pg.click('#c', position={'x': 200, 'y': 520}); print('gain', pg.evaluate('light'), '| button:', pg.inner_text('#light'), '| hint hidden:', not pg.locator('#hint').is_visible())
        shots('on'); pg.click('#light'); print('undone:', pg.evaluate('light'), pg.inner_text('#light'), '| still live:', not pg.locator('#paused').is_visible(), '| errors', errs); b.close()
finally: srv.terminate()
