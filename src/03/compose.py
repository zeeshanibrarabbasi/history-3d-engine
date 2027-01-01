"""Clean picture + captions and numbers (+ later: opening and corner logo) + sound. compose.py PART PARTS | compose.py join OUT"""
import sys,subprocess,importlib.util,json,glob,numpy as np,skia
W,H,FPS=1920,1080,24;sp=importlib.util.spec_from_file_location('o','videos/03-tyre-full/overlay.py');O=importlib.util.module_from_spec(sp);sp.loader.exec_module(O);N=int(O.DUR*FPS)
if sys.argv[1]!='join':
    i,n=int(sys.argv[1]),int(sys.argv[2]);C=sorted(glob.glob('out/03b/clean_???.mp4'));q=C[len(C)*i//n:len(C)*(i+1)//n];f=int(q[0][-7:-4])*96
    open(f'/tmp/cl{i}.txt','w').write(''.join(f"file '/home/claude/history-3d-engine/{x}'\n" for x in q))
    r=subprocess.Popen(f'ffmpeg -v error -f concat -safe 0 -i /tmp/cl{i}.txt -f rawvideo -pix_fmt rgba -',shell=True,stdout=subprocess.PIPE,bufsize=W*H*8)
    w=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgba -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -b:v 6000k -maxrate 11000k -bufsize 16000k -g 48 -pix_fmt yuv420p out/03/fin_{i:02d}.mp4',shell=True,stdin=subprocess.PIPE)
    while True:
        b=r.stdout.read(W*H*4)
        if len(b)<W*H*4:break
        t=f/FPS
        if any(a<=t<e for a,e,_ in O.G) or any(a<=t<e for _,a,e in O.NUMS):
            A=np.frombuffer(b,np.uint8).reshape(H,W,4).copy();s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);O.draw(s.getCanvas(),t,W);s.flushAndSubmit() if hasattr(s,'flushAndSubmit') else None;b=A.tobytes()
        w.stdin.write(b);f+=1
    w.stdin.close();w.wait();print(i,f)
else:
    C=sorted(glob.glob('out/03/fin_??.mp4'));open('/tmp/fin.txt','w').write(''.join(f"file '/home/claude/history-3d-engine/{x}'\n" for x in C))
    subprocess.run(f"ffmpeg -y -v error -f concat -safe 0 -i /tmp/fin.txt -i videos/03-tyre-full/mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart {sys.argv[2]}",shell=True,check=True)
