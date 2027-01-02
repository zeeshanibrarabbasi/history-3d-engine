"""render.py JOB JOBS LIST OUT : 1920x1080, chunks of 48 pictures. LIST = all | 3,7,12-15"""
import sys,time,base64,subprocess,os,json
from playwright.sync_api import sync_playwright as P
j,n,L,D=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4];W,H=(sys.argv[5] if len(sys.argv)>5 else '1920x1080').split('x');N=int(json.load(open('film/t.json'))['D']*24);K=48;C=-(-N//K);os.makedirs(D,exist_ok=True)
want=list(range(C)) if L=='all' else sorted({k for p in L.split(',') for k in range(int(p.split('-')[0]),int(p.split('-')[-1])+1)});mine=want[j::n]
if not mine:sys.exit()
port=str(8700+j);srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(600000);g.goto(f'http://localhost:{port}/film/index.html?w={W}&h={H}&aa=0');g.wait_for_function('window.READY')
    for k in mine:
        t0=time.time();o=f'{D}/p{k:03d}.mp4';pr=subprocess.Popen(f'ffmpeg -y -loglevel error -f image2pipe -c:v mjpeg -r 24 -i - -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p {o}',shell=True,stdin=subprocess.PIPE)
        for f in range(k*K,min(N,(k+1)*K)):pr.stdin.write(base64.b64decode(g.evaluate(f'shot({f/24},.97)').split(',')[1]))
        pr.stdin.close();assert pr.wait()==0;print(k,round(time.time()-t0),'s',flush=True)
finally:srv.kill()
