"""Renders only the shots listed in changed.py and keeps all other pictures of the last version: render_changed.py WORKER WORKERS  (out/03b -> out/03c)"""
import sys,time,base64,subprocess,os,json,io
sys.path.insert(0,'src/03')
from changed import CH
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright as P
w,n=int(sys.argv[1]),int(sys.argv[2]);FPS=24;M=json.load(open('videos/03-tyre-full/shots.json'));N=int(M['DUR']*FPS);K=96;os.makedirs('out/03c',exist_ok=True)
def shot(f):
    t=f/FPS
    for i,x in enumerate(M['L']):
        if x['a']<=t<x['e']:return i
    return -1
new={f for f in range(N) if shot(f) in CH};parts=-(-N//K);todo=[]
for k in range(parts):
    o=f'out/03c/clean_{k:03d}.mp4'
    if not any(f in new for f in range(k*K,min(N,(k+1)*K))):
        if not os.path.exists(o):os.link(f'out/03b/clean_{k:03d}.mp4',o)
    else:todo.append(k)
if w==0:print('new pictures',len(new),'parts',len(todo),flush=True)
port=str(8600+w);srv=subprocess.Popen([sys.executable,'-m','http.server',port],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.set_default_timeout(300000);g.goto(f'http://localhost:{port}/videos/03-tyre-full/index.html?w=1920&h=1080');g.wait_for_function('window.READY')
    for k in(todo if w==0 else todo[::-1]):
        o=f'out/03c/clean_{k:03d}.mp4';lk=o+'.lock'
        if os.path.exists(o):continue
        if os.path.exists(lk):
            try:os.kill(int(open(lk).read()),0);continue
            except(OSError,ValueError):pass
        open(lk,'w').write(str(os.getpid()));t0=time.time();F=range(k*K,min(N,(k+1)*K));old={}
        if any(f not in new for f in F):
            r=subprocess.run(['ffmpeg','-v','error','-i',f'out/03b/clean_{k:03d}.mp4','-f','rawvideo','-pix_fmt','yuv420p','-'],capture_output=True).stdout;z=1920*1080*3//2;old={k*K+i:r[i*z:(i+1)*z] for i in range(len(r)//z)}
        pr=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt yuv420p -s 1920x1080 -r {FPS} -i - -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p {o}.part.mp4',shell=True,stdin=subprocess.PIPE)
        for f in F:
            if f in new:
                j=base64.b64decode(g.evaluate(f'shot({f/FPS},.97)').split(',')[1]);y=subprocess.run(['ffmpeg','-v','error','-f','mjpeg','-i','-','-vf','scale=out_range=tv','-f','rawvideo','-pix_fmt','yuv420p','-'],input=j,capture_output=True).stdout
            else:y=old[f]
            pr.stdin.write(y)
        pr.stdin.close();assert pr.wait()==0;os.rename(o+'.part.mp4',o);os.remove(lk);print(k,round(time.time()-t0),'s',flush=True)
finally:srv.kill()
