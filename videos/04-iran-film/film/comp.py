"""comp.py PARTSDIR OUT [A B]: parts + words + sound"""
import sys,subprocess,json,glob,os,numpy as np,skia
sys.path.insert(0,'film');import overlay as O
D,out=sys.argv[1],sys.argv[2];W,H=1920,1080;N=int(json.load(open('film/t.json'))['D']*24);C=-(-N//48);miss=[k for k in range(C) if not os.path.exists(f'{D}/p{k:03d}.mp4')]
if miss:print('missing',miss);sys.exit(1)
open('pl.txt','w').write(''.join(f"file '/home/claude/geo/{D}/p{k:03d}.mp4'\n" for k in range(C)))
r=subprocess.Popen('ffmpeg -v error -f concat -safe 0 -i pl.txt -f rawvideo -pix_fmt rgba -',shell=True,stdout=subprocess.PIPE,bufsize=W*H*8)
w=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgba -s {W}x{H} -r 24 -i - -i film/mix.wav -map 0:v -map 1:a -c:v libx264 -preset fast -b:v 9000k -maxrate 14000k -bufsize 20000k -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart -shortest {out}',shell=True,stdin=subprocess.PIPE);f=0
while True:
    b=r.stdout.read(W*H*4)
    if len(b)<W*H*4:break
    A=np.frombuffer(b,np.uint8).reshape(H,W,4).copy();s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);O.draw(s.getCanvas(),f/24);w.stdin.write(A.tobytes());f+=1
w.stdin.close();w.wait();print('frames',f,'of',N)
