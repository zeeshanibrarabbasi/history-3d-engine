"""12 pictures a second of all shots at small size; finds things that pop or jump: jump.py PART PARTS ; jump.py report"""
import sys,json,time,base64,subprocess,os,io
import numpy as np
from PIL import Image
sys.path.insert(0,"src/03");from changed import CH
L=json.load(open('videos/03-tyre-full/shots.json'))['L']
if sys.argv[1]!='report':
    from playwright.sync_api import sync_playwright as P
    i,n=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('/tmp/jp',exist_ok=True);port=str(8500+i)
    srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    try:
      with P() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(200000);g.goto(f'http://localhost:{port}/videos/03-tyre-full/index.html?w=320&h=180');g.wait_for_function('window.READY')
        for k,x in enumerate(L):
            if k%n!=i or (CH and k not in CH):continue
            m=int((x['e']-x['a'])*12);o=f'/tmp/jp/{k:03d}.npy'
            if os.path.exists(o):continue
            A=[]
            for f in range(m):A.append(np.asarray(Image.open(io.BytesIO(base64.b64decode(g.evaluate(f"shot({x['a']+.01+f/12},.9)").split(',')[1]))).convert('L').resize((160,90)),float))
            np.save(o,np.array(A,np.float32))
    finally:srv.kill()
else:
    for k,x in enumerate(L):
        try:A=np.load(f'/tmp/jp/{k:03d}.npy')
        except:continue
        d=np.abs(np.diff(A,axis=0))[:,:88].reshape(len(A)-1,11,8,20,8).mean((2,4));m=d.max((1,2));r=[]
        for f in range(1,len(m)-1):
            nb=max(m[f-1],m[f+1],np.median(m))
            if m[f]>14 and m[f]>1.9*nb:r.append(f"{x['a']+(f+1)/12:.2f}({m[f]:.0f}/{nb:.0f} @{np.unravel_index(d[f].argmax(),d[f].shape)[1]*8/160:.2f},{np.unravel_index(d[f].argmax(),d[f].shape)[0]*8/90:.2f})")
        if r:print(k,x['id'],' '.join(r))
