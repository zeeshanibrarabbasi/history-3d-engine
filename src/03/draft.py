"""low check film: draft.py PART PARTS -> /tmp/dr/NNNNN.jpg at 4 pictures a second"""
import sys,json,time,base64,subprocess,os
from playwright.sync_api import sync_playwright as P
i,n=int(sys.argv[1]),int(sys.argv[2]);D=json.load(open('videos/03-tyre-full/shots.json'))['DUR'];os.makedirs('/tmp/dr',exist_ok=True);port=str(8300+i)
srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);N=int(D*4)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(200000);g.goto(f'http://localhost:{port}/videos/03-tyre-full/index.html?w=480&h=270');g.wait_for_function('window.READY')
    for f in range(N*i//n,N*(i+1)//n):
        o=f'/tmp/dr/{f:05d}.jpg'
        if not os.path.exists(o):open(o,'wb').write(base64.b64decode(g.evaluate(f'shot({f/4+.02},.85)').split(',')[1]))
finally:srv.kill()
