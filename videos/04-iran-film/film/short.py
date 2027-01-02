"""short.py PARTSDIR OUT: vertical cut of the opening, 27.6 s"""
import sys,subprocess,json,glob,os,numpy as np,skia
sys.path.insert(0,'film');import overlay as O
D,out=sys.argv[1],sys.argv[2];W,H=1080,1920;N=int(27.55*24);C=-(-N//48);miss=[k for k in range(C) if not os.path.exists(f'{D}/p{k:03d}.mp4')]
if miss:print('missing',miss);sys.exit(1)
subprocess.run("ffmpeg -y -v error -i film/mix.wav -t 27.55 -af afade=t=out:st=27.1:d=0.45 film/short.wav",shell=True,check=True)
def vd(c,t):
    for a,b,s in O.G:
        if a<=t<b:
            w=s.split();L=[s] if len(s)<19 else min(([' '.join(w[:i]),' '.join(w[i:])] for i in range(1,len(w))),key=lambda q:abs(len(q[0])-len(q[1])))
            for i,l in enumerate(L):O.text(c,l,540,1330+i*92,min(80,80*20/max(20,len(l))),O.CAP,(255,255,255),O.ss(a-.03,a+.08,t),h=((11,.85),(4,.7)))
    for a,b,s in O.CR:
        o=O.ss(a,a+.25,t)*(1-O.ss(b-.2,b,t))
        if o>0:O.text(c,s,540,1515,30,O.CAP,(232,237,245),o*.95,h=((6,.9),(3,.7)))
open('ps.txt','w').write(''.join(f"file '/home/claude/geo/{D}/p{k:03d}.mp4'\n" for k in range(C)))
r=subprocess.Popen('ffmpeg -v error -f concat -safe 0 -i ps.txt -f rawvideo -pix_fmt rgba -',shell=True,stdout=subprocess.PIPE,bufsize=W*H*8)
w=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgba -s {W}x{H} -r 24 -i - -i film/short.wav -map 0:v -map 1:a -c:v libx264 -preset fast -b:v 9000k -maxrate 14000k -bufsize 20000k -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart -shortest {out}',shell=True,stdin=subprocess.PIPE);f=0
while True:
    b=r.stdout.read(W*H*4)
    if len(b)<W*H*4:break
    A=np.frombuffer(b,np.uint8).reshape(H,W,4).copy();s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);vd(s.getCanvas(),f/24);w.stdin.write(A.tobytes());f+=1
w.stdin.close();w.wait();print('frames',f,'of',N)
