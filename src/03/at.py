"""full-size stills at exact times: at.py W t1,t2,... -> /tmp/at/<t>.jpg"""
import sys,time,base64,subprocess,os,random
from playwright.sync_api import sync_playwright as P
W=int(sys.argv[1]);H=W*9//16;os.makedirs('/tmp/at',exist_ok=True);port=str(random.randint(8200,8900));srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(200000);g.on('console',lambda m:print(m.text[:300]) if m.type=='error' and '404' not in m.text else 0)
    g.goto(f'http://localhost:{port}/videos/03-tyre-full/index.html?w={W}&h={H}');g.wait_for_function('window.READY')
    for t in sys.argv[2].split(','):
        a=time.time();d=g.evaluate(f'shot({t})');open(f'/tmp/at/{t}.jpg','wb').write(base64.b64decode(d.split(',')[1]));print(t,round(time.time()-a,2))
finally:srv.kill()
