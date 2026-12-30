"""Stills: python shot.py videos/01-dura WIDTH HEIGHT t1 t2 ... -> /tmp/st"""
import sys,time,base64,subprocess,os
from playwright.sync_api import sync_playwright as P
v,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);os.makedirs('/tmp/st',exist_ok=True)
srv=subprocess.Popen([sys.executable,'-m','http.server','8131'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page();g.set_default_timeout(200000);n=[0]
    def log(m):
        if m.type in('error','warning') and 'ReadPix' not in m.text and '404' not in m.text and n[0]<5:n[0]+=1;print('LOG',m.text[:1500])
    g.on('console',log);g.on('pageerror',lambda e:print('ERR',str(e)[:600],(e.stack or '')[:500]))
    t0=time.time();g.goto(f'http://localhost:8131/{v}/index.html?w={w}&h={h}');g.wait_for_function('window.READY',timeout=180000);print('load',round(time.time()-t0,1))
    for t in map(float,sys.argv[4:]):
        t0=time.time();d=g.evaluate(f'shot({t})');open(f'/tmp/st/{t:06.1f}.jpg','wb').write(base64.b64decode(d.split(',')[1]));print(t,round(time.time()-t0,1),flush=True)
finally:srv.kill()
