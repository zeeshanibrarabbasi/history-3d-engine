"""render.py WORKER WORKERS W H N OUTDIR : parts of 24 pictures"""
import sys,time,base64,subprocess,os,json
from playwright.sync_api import sync_playwright as P
w,n,W,H,S,D=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5],sys.argv[6];N=json.load(open('cues.json'))['N'];K=24;parts=-(-N//K);os.makedirs(D,exist_ok=True);port=str(8700+w+os.getpid()%90*2)
srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(300000);g.goto(f'http://localhost:{port}/index.html?w={W}&h={H}&aa=0');g.wait_for_function('window.READY')
    for k in (range(parts) if w==0 else range(parts-1,-1,-1)):
        o=f'{D}/p{k:02d}.mp4'
        if os.path.exists(o):continue
        try:os.close(os.open(o+'.lock',os.O_CREAT|os.O_EXCL))
        except FileExistsError:continue
        t0=time.time();pr=subprocess.Popen(f'ffmpeg -y -loglevel error -f image2pipe -c:v mjpeg -r 24 -i - -c:v libx264 -preset veryfast -crf 11 -pix_fmt yuv420p {o}.part.mp4',shell=True,stdin=subprocess.PIPE)
        for f in range(k*K,min(N,(k+1)*K)):pr.stdin.write(base64.b64decode(g.evaluate(f'shot({f/24},.97{"" if S=="0" else ","+S})').split(',')[1]))
        pr.stdin.close();assert pr.wait()==0;os.rename(o+'.part.mp4',o);os.remove(o+'.lock');print(k,round(time.time()-t0),'s',flush=True)
finally:srv.kill()
