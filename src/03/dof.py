"""Focus table for the lens: shots where somebody is big in the picture get a soft far background."""
import sys,time,subprocess,json,math
from playwright.sync_api import sync_playwright as P
L=json.load(open('videos/03-tyre-full/shots.json'))['L'];srv=subprocess.Popen([sys.executable,'-m','http.server','8183'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);out={}
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(200000);g.goto('http://localhost:8183/videos/03-tyre-full/index.html?w=160&h=90');g.wait_for_function('window.READY')
    for i,x in enumerate(L):
        r=[]
        for u in(.02,.5,.98):
            t=x['a']+(x['e']-x['a'])*u;f=[m for m in g.evaluate(f'folk({t})') if abs(m[4])<.62 and abs(m[5])<1 and m[6]>260]
            if f:m=max(f,key=lambda m:m[6]*(1-.5*abs(m[4])));r.append((t,m[6],m[1:4],m[0]))
        if len(r)<3 or i in(95,):continue
        D=[g.evaluate(f'camDist({a[0]},{json.dumps(a[2])})') for a in r]
        sz=min(a[1] for a in r);m=round(1.6+3.4*min(1,(sz-260)/420),2);out[i]=[round(r[0][0],2),round(r[2][0],2),round(D[0],1),round(D[2],1),m];print(i,x['id'],out[i],[a[1] for a in r],[a[3] for a in r])
finally:srv.kill()
json.dump(out,open('src/03/dof.json','w'))
