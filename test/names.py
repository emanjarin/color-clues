"""Color names the app gives to every pencil, in the live video frame and in the six photos. Uses the page's own code."""
import json, os, subprocess, sys, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '../tools'))
from playwright.sync_api import sync_playwright
os.environ.setdefault('PYTHONWARNINGS', 'ignore')
CAPS = json.load(open(os.path.join(here, 'data/pencils.json'))); VID = json.load(open(os.path.join(here, 'data/video.json')))
SAID = {739:'brown-gray',709:'black',754:'pink',723:'red',748:'very dark blue',705:'gray',764:'purple',779:'dark green',744:'dark blue',721:'dark yellow',775:'dark green',770:'light green',711:'yellow',734:'brown',751:'light pink',720:'orange',778:'olive green',725:'garnet',730:'brown',710:'yellow',701:'white',765:'lilac',743:'dark blue',740:'light blue'}
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8795', '-d', os.path.join(here, '../assets')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); pg = b.new_page(locale='en-US'); pg.goto('http://localhost:8795/index.html'); pg.wait_for_function('!!P')
        f = lambda c: ' '.join(pg.evaluate('c=>nameOf(readSpot([...c,255]))', c)).strip()
        for k, said in SAID.items(): print('%d %-15s video: %-26s photos: %s' % (k, said, f(VID[str(k)]), ' | '.join(f(c) for c in CAPS[str(k)])))
        b.close()
finally: srv.terminate()
