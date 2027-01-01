"""QA on the finished picture: check_render.py jump  (things that pop between two frames) | check_render.py sheet K0 K1 FPS COLS OUT"""
import sys,glob,subprocess,json,numpy as np
D='out/03c';L=json.load(open('videos/03-tyre-full/shots.json'))['L'];cuts=[x['a'] for x in L]
if sys.argv[1]=='jump':
    prev=None;rows=[];T=[]
    for f in sorted(glob.glob(D+'/clean_???.mp4')):
        k=int(f[-7:-4]);b=subprocess.run(f'ffmpeg -v error -i {f} -vf scale=192:108:flags=area -pix_fmt gray -f rawvideo -',shell=True,capture_output=True).stdout;A=np.frombuffer(b,np.uint8).reshape(-1,108,192).astype(np.float32)
        for i,a in enumerate(A):T.append(((k*96+i)/24,a))
    import bisect
    M=[]
    for (t0,a),(t1,b) in zip(T,T[1:]):
        cut=any(t0<c<=t1+1e-4 for c in cuts) or t1-t0>.05;d=np.abs(b-a).reshape(18,6,24,8).mean((1,3));M.append((t1,-1 if cut else d.max(),np.unravel_index(d.argmax(),d.shape)))
    for i in range(3,len(M)-3):
        m=M[i][1];nb=[M[j][1] for j in (i-3,i-2,i-1,i+1,i+2,i+3) if M[j][1]>=0]
        if m>11 and nb and m>2.2*max(np.median(nb),1.5) and m>1.5*sorted(nb)[-2]:print(f'{M[i][0]:.3f}',L[bisect.bisect(cuts,M[i][0]+1e-3)-1]['id'],round(float(m)),'near',round(float(np.median(nb))),'at',round(M[i][2][1]/24,2),round(M[i][2][0]/18,2))
else:
    a,b,fps,co,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],int(sys.argv[5]),sys.argv[6];k0,k1=int(a*24)//96,int(b*24-1)//96
    open('/tmp/cs.txt','w').write(''.join(f"file '/home/claude/history-3d-engine/{D}/clean_{k:03d}.mp4'\n" for k in range(k0,k1+1)))
    w=1920//co;n=int((b-a)*float(fps)+.5);subprocess.run(f"ffmpeg -y -v error -f concat -safe 0 -i /tmp/cs.txt -ss {a-k0*4} -t {b-a} -vf 'fps={fps},scale={w}:-2,tile={co}x{-(-n//co)}' -frames:v 1 -q:v 3 {out}",shell=True,check=True)
