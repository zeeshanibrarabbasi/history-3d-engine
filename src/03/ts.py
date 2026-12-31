import json,subprocess,sys
from playwright.sync_api import sync_playwright as P
import time
srv=subprocess.Popen([sys.executable,'-m','http.server','8133'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.on('console',lambda m:print(m.text[:900]) if m.type=='error' and '404' not in m.text else None);g.on('pageerror',lambda e:print('ERR',str(e)[:500],(e.stack or '')[:400]))
    g.goto('http://localhost:8133/videos/03-tyre-full/index.html?w=320&h=180');g.wait_for_function('window.READY',timeout=180000);json.dump(g.evaluate('META'),open('videos/03-tyre-full/shots.json','w'))
srv.kill()
M=json.load(open('videos/03-tyre-full/shots.json'));print(M['DUR'],len(M['L']))
for x in M['L']:
    r=(x['o'][1]-x['o'][0])/(x['e']-x['a']) if x.get('o') else 0
    print(f"{x['a']:7.2f} {x['e']-x['a']:5.2f} {x['id']:10s} {r:.2f}" if r else f"{x['a']:7.2f} {x['e']-x['a']:5.2f} {x['id']}")
