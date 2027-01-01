"""Clean picture (no words, no logo) in 4-second parts that survive a stop: render_clean.py WORKER WORKERS -> out/03c/clean_NNN.mp4"""
import sys,time,base64,subprocess,os,json,io
from playwright.sync_api import sync_playwright as P
w,n=int(sys.argv[1]),int(sys.argv[2]);FPS=24;D=json.load(open('videos/03-tyre-full/shots.json'))['DUR'];N=int(D*FPS);K=96;parts=-(-N//K);os.makedirs('out/03c',exist_ok=True);port=str(8600+w)
srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(300000);g.goto(f'http://localhost:{port}/videos/03-tyre-full/index.html?w=1920&h=1080');g.wait_for_function('window.READY')
    order=list(range(parts)) if w==0 else list(range(parts))[::-1]
    for k in order:
        o=f'out/03c/clean_{k:03d}.mp4';lk=o+'.lock'
        if os.path.exists(o) or os.path.exists(lk):continue
        open(lk,'w').write(str(os.getpid()));t0=time.time()
        pr=subprocess.Popen(f'ffmpeg -y -loglevel error -f image2pipe -c:v mjpeg -r {FPS} -i - -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p -color_range tv {o}.part.mp4',shell=True,stdin=subprocess.PIPE)
        for f in range(k*K,min(N,(k+1)*K)):pr.stdin.write(base64.b64decode(g.evaluate(f'shot({f/FPS},.97)').split(',')[1]))
        pr.stdin.close();assert pr.wait()==0;os.rename(o+'.part.mp4',o);os.remove(lk);print(k,round(time.time()-t0),'s',flush=True)
finally:srv.kill()
