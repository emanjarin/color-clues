"""Watch the debug app on a USB phone: graphics, camera size, speed, test answers. Reads app state only, never images.
Usage: ./build.sh install; python3 test/phone.py [minutes]   (0 = one look)"""
import json, re, subprocess, sys, time
from playwright.sync_api import sync_playwright
adb = lambda *a: subprocess.run(('adb',) + a, capture_output=True, text=True).stdout
def port():
    pid = adb('shell', 'pidof', 'cat.colorclues').strip()
    if not pid: return False
    adb('forward', 'tcp:9333', 'localabstract:webview_devtools_remote_' + pid); return True
STATE = """()=>({gl:!!U,table:P&&P.length,gpu:(e=>e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):'?')(gl.getExtension('WEBGL_debug_renderer_info')),
 video:[v.videoWidth,v.videoHeight],live:!!v.srcObject,hidden:document.hidden,screen:['home','pick','test','reveal'].find(s=>!$(s).hidden)||'camera',state:S,light,hits,steps,tally,result:$('reveal').hidden?'':$('verdict').textContent,message:$('msg').style.display==='flex'?$('msg').textContent:''})"""
FPS = """()=>new Promise(r=>{let n=0,c=0,t0=performance.now();const f=()=>{n++;const d=performance.now()-t0;d<3000?requestAnimationFrame(f):r({screen:Math.round(n/d*1000),camera:Math.round(c/d*1000)})};
 const g=()=>{c++;v.requestVideoFrameCallback(g)};v.requestVideoFrameCallback&&v.requestVideoFrameCallback(g);requestAnimationFrame(f)})"""
end = time.time() + 60 * float(sys.argv[1] if len(sys.argv) > 1 else 0); last = None; speeds = 0
with sync_playwright() as p:
    while True:
        try:
            if port():
                b = p.chromium.connect_over_cdp('http://localhost:9333'); pg = b.contexts[0].pages[0]
                while True:
                    s = pg.evaluate(STATE)
                    if s != last: print(time.strftime('%H:%M:%S'), json.dumps(s), flush=True); last = s
                    if s['live'] and s['video'][0] and not s['hidden'] and speeds < 5: print('   fps', pg.evaluate(FPS), flush=True); speeds += 1
                    if time.time() > end: break
                    time.sleep(2)
        except Exception as e: print(time.strftime('%H:%M:%S'), 'lost:', str(e).splitlines()[0][:150], flush=True)
        if time.time() > end: break
        time.sleep(3)
