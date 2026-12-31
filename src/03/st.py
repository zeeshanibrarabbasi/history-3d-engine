"""stills by shot id: st.py W 'id1,id2|all' u1,u2,..  -> /tmp/st/<n>_<id>_<u>.jpg and contact sheets /tmp/sheet_k.jpg"""
import sys,json,time,base64,subprocess,os,glob,random
from playwright.sync_api import sync_playwright as P
from PIL import Image,ImageDraw
W=int(sys.argv[1]);H=W*9//16;M=json.load(open('videos/03-tyre-full/shots.json'));want=sys.argv[2].split(',');us=[float(x) for x in sys.argv[3].split(',')];cols=int(sys.argv[4]) if len(sys.argv)>4 else 4
os.makedirs('/tmp/st',exist_ok=True);[os.remove(f) for f in glob.glob('/tmp/st/*.jpg')+glob.glob('/tmp/sheet_*.jpg')];port=str(random.randint(8200,8900))
srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);out=[]
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(200000)
    n=[0]
    def log(m):
        if m.type in('error',) and '404' not in m.text and n[0]<4:n[0]+=1;print(m.text[:700])
    g.on('console',log);g.on('pageerror',lambda e:print('ERR',str(e)[:400],(e.stack or '')[:300]))
    g.goto(f'http://localhost:{port}/videos/03-tyre-full/index.html?w={W}&h={H}');g.wait_for_function('window.READY');L=g.evaluate('META')['L']
    for i,x in enumerate(L):
        if want[0]=='new' and x['id']=='old' or want[0] not in('all','new') and x['id'] not in want and str(i) not in want:continue
        for u in us:
            t=u if u>1 else x['a']+(x['e']-x['a'])*u
            try:d=g.evaluate(f'shot({t})')
            except Exception as e:print(x['id'],str(e)[:300]);continue
            f=f"/tmp/st/{i:03d}_{x['id']}_{u}.jpg";open(f,'wb').write(base64.b64decode(d.split(',')[1]));out.append((f,f"{x['id']} {u} {t:.1f}"))
finally:srv.kill()
w=1920//cols;h=w*9//16;per=cols*max(1,int(1900//h))
for k in range(0,len(out),per):
    c=out[k:k+per];r=-(-len(c)//cols);S=Image.new('RGB',(1920,h*r))
    for i,(f,n) in enumerate(c):
        a=Image.open(f).resize((w,h));d=ImageDraw.Draw(a);d.rectangle((0,0,8+6*len(n),14),fill=(0,0,0));d.text((4,2),n,fill='yellow');S.paste(a,(i%cols*w,i//cols*h))
    S.save(f'/tmp/sheet_{k//per}.jpg',quality=88)
print(len(out),'stills')
