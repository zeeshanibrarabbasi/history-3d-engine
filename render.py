"""Render frames [i/n) of the film with captions, straight into one mp4 segment."""
import sys,time,base64,json,subprocess
import skia
from film import S,E_,T,CAPS,ss,cl,text,NUM,CAP
from playwright.sync_api import sync_playwright as P
W,H,FPS=1920,1080,24
def big(c,t,s,a,b,x,y,size=128):
    o=ss(a,a+.18,t)*(1-ss(b-.25,b,t))
    if o>0:text(c,s,x,y,size*(1+.12*(1-ss(a,a+.25,t))),NUM,(255,240,208),o)
def over(c,t):
    big(c,t,'½ mile',3.0,E_[0]+.4,1010,860);big(c,t,'332 BC',S[1]+.1,S[1]+2.0,960,190);big(c,t,'7 months',S[4]+.05,E_[4]+.25,540,190)
    if t>S[5]+4.4:big(c,t,f'{int(2300*ss(S[5]+4.4,E_[5]-.3,t)/10)*10:,} years',S[5]+4.4,E_[5]+.3,960,190)
    for a,b,s in CAPS:
        if a<=t<b:text(c,s.rstrip('.,'),W/2,H-70,64,CAP,(255,255,255),ss(a-.01,a+.08,t))

i,n=int(sys.argv[1]),int(sys.argv[2]);N=int((E_[-1]+1.6)*FPS)
pr=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgba -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p out/seg_{i:03d}.mp4',shell=True,stdin=subprocess.PIPE)
srv=subprocess.Popen([sys.executable,'-m','http.server','8123'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);t0=time.time();fs=range(N*i//n,N*(i+1)//n)
try:
    with P() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=b.new_page();g.set_default_timeout(280000);g.goto('http://localhost:8123/gl/index.html');g.wait_for_function('window.READY')
        s=skia.Surface(W,H)
        for f in fs:
            d=base64.b64decode(g.evaluate(f'shot({f/FPS},.97)').split(',')[1])
            with s as c:c.drawImage(skia.Image.MakeFromEncoded(skia.Data(d)),0,0);over(c,f/FPS)
            pr.stdin.write(s.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType).tobytes())
finally:
    srv.kill()
pr.stdin.close();assert pr.wait()==0
print(f'{len(fs)} frames, {(time.time()-t0)/len(fs):.2f} s/frame')
