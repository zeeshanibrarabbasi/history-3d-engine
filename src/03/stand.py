"""Who floats, who is buried, who has no room? stand.py [shot numbers]"""
import sys,time,subprocess,json,collections
from playwright.sync_api import sync_playwright as P
L=json.load(open('videos/03-tyre-full/shots.json'))['L'];want=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(len(L))
srv=subprocess.Popen([sys.executable,'-m','http.server','8181'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(200000);g.on('pageerror',lambda e:print('ERR',str(e)[:300]))
    g.goto('http://localhost:8181/videos/03-tyre-full/index.html?w=160&h=90');g.wait_for_function('window.READY')
    for i in want:
        x=L[i];c=collections.defaultdict(list);bad=collections.Counter();t0=time.time()
        for u in(.02,.35,.7,.98):
            for m in g.evaluate(f"standAt({x['a']+u*(x['e']-x['a'])})"):
                if m[1]=='NOTHING UNDER':bad[f'{m[0]} nothing under ({m[2]},{m[3]},{m[4]})' if m[5]<400 else f'{m[0]} far nothing']+=1
                elif m[1]=='NO ROOM':bad[m[0]+' NO ROOM']+=1
                else:c[m[0]].append(m[1])
        big={k:(min(v),max(v)) for k,v in c.items() if min(v)<-.8 or max(v)>.8}
        print(i,x['id'],round(x['a'],1),f'{time.time()-t0:.1f}s','moved:',big,'| BAD',dict(list(bad.items())[:6]) if bad else '-',flush=True)
finally:srv.kill()
