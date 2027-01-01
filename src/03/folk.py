"""Finds people who pop in or out of the picture, glide, or step too slowly/too fast. folk.py WORKER WORKERS [fps] [shots]"""
import sys,time,subprocess,json,collections,math
from playwright.sync_api import sync_playwright as P
w,n=int(sys.argv[1]),int(sys.argv[2]);fps=float(sys.argv[3]) if len(sys.argv)>3 else 6;L=json.load(open('videos/03-tyre-full/shots.json'))['L'];want=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(len(L))
SK=dict(march=9.36,carry=7.9,run=10.93,alexr=10.93,alexw=8.15,persw=6,herow=6.97);port=str(8190+w);srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);dt=1/24
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(200000);g.goto(f'http://localhost:{port}/videos/03-tyre-full/index.html?w=160&h=90');g.wait_for_function('window.READY')
    for i in want:
        if i%n!=w:continue
        x=L[i];pops=[];sp=collections.defaultdict(list);N=max(2,int((x['e']-x['a'])*fps))
        for q in range(N):
            t=x['a']+.01+q/fps
            if t+dt>=x['e']:break
            A,B=g.evaluate(f'[folk({t}),folk({t+dt})]')
            for X,Y,sg in((A,B,'gone'),(B,A,'new')):
                by=collections.defaultdict(list)
                for m in Y:by[m[0]].append(m)
                for m in X:
                    if abs(m[4])>.93 or abs(m[5])>.9 or m[6]<14:continue
                    d=min((math.dist(m[1:4],o[1:4]) for o in by[m[0]]),default=99)
                    if d>3.2:pops.append((round(t,2),sg,m[0],[round(v) for v in m[1:4]],m[6]))
                    elif sg=='gone' and m[0] in SK:sp[m[0]].append(d/dt)
        c=collections.Counter((a[1],a[2]) for a in pops)
        print(i,x['id'],round(x['a'],1),'POPS',dict(c),pops[:3],'| steps/s',{k:round(sorted(v)[len(v)//2]/SK[k]*2,1) for k,v in sp.items()},flush=True)
finally:srv.kill()
