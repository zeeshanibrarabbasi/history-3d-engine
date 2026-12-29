"""python render.py VIDEO_DIR PART PARTS [WIDTH FPS]  ->  out/seg_PART.mp4 (picture with captions, no sound)"""
import sys,time,base64,subprocess,importlib.util
import skia
from playwright.sync_api import sync_playwright as P
V=sys.argv[1].rstrip('/');i,n=int(sys.argv[2]),int(sys.argv[3]);W=int(sys.argv[4]) if len(sys.argv)>4 else 1920;FPS=int(sys.argv[5]) if len(sys.argv)>5 else 24;H=W*9//16
sp=importlib.util.spec_from_file_location('overlay',V+'/overlay.py');O=importlib.util.module_from_spec(sp);sp.loader.exec_module(O)
N=int(O.DUR*FPS);fs=range(N*i//n,N*(i+1)//n);port=8140+i
pr=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgba -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p out/seg_{i:03d}.mp4',shell=True,stdin=subprocess.PIPE)
srv=subprocess.Popen([sys.executable,'-m','http.server',str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);t0=time.time()
try:
    with P() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=b.new_page();g.set_default_timeout(280000);g.goto(f'http://localhost:{port}/{V}/index.html?w={W}&h={H}');g.wait_for_function('window.READY');s=skia.Surface(W,H)
        for k,f in enumerate(fs):
            d=base64.b64decode(g.evaluate(f'shot({f/FPS},.97)').split(',')[1])
            with s as c:c.drawImage(skia.Image.MakeFromEncoded(skia.Data(d)),0,0);O.draw(c,f/FPS,W)
            pr.stdin.write(s.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType).tobytes())
            if k%50==0:print(k,len(fs),f'{(time.time()-t0)/(k+1):.2f} s/frame',flush=True)
finally:srv.kill()
pr.stdin.close();assert pr.wait()==0
