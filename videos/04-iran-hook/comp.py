import sys,subprocess,json,numpy as np,skia,overlay as O
D,out=sys.argv[1],sys.argv[2];W,H=1920,1080;N=json.load(open('cues.json'))['N'];open('l.txt','w').write(''.join(f"file '/home/claude/geo/{D}/p{k:02d}.mp4'\n" for k in range(-(-N//24))))
r=subprocess.Popen('ffmpeg -v error -f concat -safe 0 -i l.txt -f rawvideo -pix_fmt rgba -',shell=True,stdout=subprocess.PIPE,bufsize=W*H*8)
w=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgba -s {W}x{H} -r 24 -i - -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -maxrate 12000k -bufsize 24000k -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest {out}',shell=True,stdin=subprocess.PIPE);f=0
while True:
    b=r.stdout.read(W*H*4)
    if len(b)<W*H*4:break
    A=np.frombuffer(b,np.uint8).reshape(H,W,4).copy();s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);O.draw(s.getCanvas(),f/24);w.stdin.write(A.tobytes());f+=1
w.stdin.close();w.wait();print(f)
