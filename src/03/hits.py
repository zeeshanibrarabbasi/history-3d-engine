"""Finds ships that pass through each other, through the wall, the piers or the road. hits.py [id,id]"""
import sys,json,time,subprocess,collections
from playwright.sync_api import sync_playwright as P
want=sys.argv[1].split(',') if len(sys.argv)>1 else None
srv=subprocess.Popen([sys.executable,'-m','http.server','8199'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
JS='''async()=>{const out=[];const M=META.L;return M.length}'''
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(300000);g.on('pageerror',lambda e:print('ERR',str(e)[:300]))
    g.goto('http://localhost:8199/videos/03-tyre-full/index.html?w=160&h=90');g.wait_for_function('window.READY');L=g.evaluate('META')['L']
    for i,x in enumerate(L):
        if want and x['id'] not in want and str(i) not in want:continue
        R=collections.Counter();E={}
        n=max(3,int((x['e']-x['a'])*2))
        for k in range(n+1):
            t=x['a']+.02+(x['e']-x['a']-.05)*k/n
            for h in g.evaluate(f'hitsAt({t})'):R[h[0]]+=1;E.setdefault(h[0],(round(t,2),h[1]))
        if R:print(i,x['id'],round(x['a'],1),dict(R),{k:v for k,v in E.items()})
finally:srv.kill()
