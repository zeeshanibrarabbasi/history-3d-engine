"""st.py OUT COLS t1,t2,.. [w h n]: stills of the scene"""
import sys,time,base64,subprocess,io
from playwright.sync_api import sync_playwright as P
from PIL import Image
o,cols,ts=sys.argv[1],int(sys.argv[2]),[float(x) for x in sys.argv[3].split(',')];w,h,n=(sys.argv[4:]+['960','540','2'])[:3] if len(sys.argv)>4 else('960','540','2')
import random;port=str(random.randint(9000,9900));srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(240000);L=[]
    g.on('console',lambda m:L.append(m.text[:900]) if m.type in('error','warning') and 'GPU stall' not in m.text else None);g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    g.goto(f'http://localhost:{port}/film/index.html?w={w}&h={h}{sys.argv[7] if len(sys.argv)>7 else ""}')
    try:g.wait_for_function('window.READY',timeout=90000)
    except Exception:print('not ready');print('\n'.join(L[:6]));sys.exit()
    I=[]
    for t in ts:
        t0=time.time();I.append(Image.open(io.BytesIO(base64.b64decode(g.evaluate(f'shot({t},.95,{n})').split(',')[1]))));print(t,round(time.time()-t0,1),'s',end=' | ',flush=True)
    print('\n'.join(L[:5]));rows=-(-len(I)//cols);W=Image.new('RGB',(int(w)*cols,int(h)*rows))
    for i,x in enumerate(I):W.paste(x,(i%cols*int(w),i//cols*int(h)))
    W.save(o,quality=92)
finally:srv.kill()
