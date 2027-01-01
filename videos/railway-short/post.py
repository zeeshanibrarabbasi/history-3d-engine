import cv2,numpy as np,json,subprocess as S,sys
from PIL import Image,ImageDraw,ImageFont
src,out,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);font=sys.argv[5];only=None;MIX=sys.argv[6];import os;TALL=H>W
FPS=24;N=1554;ws=json.load(open('w.json'));ws=ws if isinstance(ws,list) else ws['words'];L=json.load(open('voice.lines.json'));V=json.load(open('vo.json'))
KEY={'one','sink','sleepers','rains','soup','stones','round','river','grip','scatter','crush','sharp','summer','snaps','snake','more','loose','rocks','second'}
C=[]
for l,v in zip(L,V):
    tk=l['text'].split();q=[w for w in ws if l['start']-.12<=w['s']<l['end']];assert len(q)==len(tk),(tk,[w['w'] for w in q])
    d=v['start']-l['start'];g=[]
    for i,(a,b) in enumerate(zip(tk,q)):
        g.append((a,b['s']+d,b['e']+d))
        if len(g)>=4 or a[-1] in '.,?' or i==len(tk)-1 or (len(g)>=3 and len(' '.join(x[0] for x in g))>17):
            if i<len(tk)-1 and i==len(tk)-2 and len(g)<4 and a[-1] not in '.,?': continue
            C.append(g);g=[]
for i in range(len(C)-1,0,-1):
    if len(C[i])==1 and C[i-1][-1][0][-1] not in '.,?' and C[i][0][1]-C[i-1][-1][2]<.3:
        if len(C[i-1])>=4:C[i]=C[i-1][2:]+C[i];C[i-1]=C[i-1][:2]
        else:C[i-1]+=C.pop(i)
for i in range(len(C)-1):                              # no phrase may flash by: pull a word over from the next one
    while len(C[i])<4 and C[i][-1][0][-1] not in '.,?' and len(C[i+1])>1 and C[i+1][0][1]-C[i][0][1]<.50:C[i].append(C[i+1].pop(0))
print([' '.join(x[0] for x in g) for g in C])
json.dump([[g[0][1]-.06,min(g[-1][2]+.22,C[i+1][0][1]-.06 if i+1<len(C) else 99),' '.join(x[0] for x in g)] for i,g in enumerate(C)],open(os.path.join(os.path.dirname(os.path.abspath(out)),'captions.json'),'w'))
fs=int(W*.068) if TALL else int(H*.062);F=ImageFont.truetype(font,fs)
try:F.set_variation_by_axes([800])
except Exception:pass
def cap(g,t):
    im=Image.new('RGBA',(W,int(H*.16)),(0,0,0,0));dr=ImageDraw.Draw(im);sp=dr.textlength(' ',font=F);tx=[x[0].rstrip('.,') for x in g];wd=[dr.textlength(x,font=F) for x in tx];x=(W-sum(wd)-sp*(len(g)-1))/2;y=int(H*.045);sh=Image.new('L',im.size,0);ds=ImageDraw.Draw(sh);X=x
    for a,w in zip(tx,wd):ds.text((X,y+3),a,font=F,fill=255);X+=w+sp
    s=cv2.GaussianBlur(np.array(sh),(0,0),min(W,H)*.007);s=np.clip(s.astype(float)*1.5,0,215);X=x
    for a,w,(r,b,e) in zip(tx,wd,g):
        k=r.lower().strip('.,?')in KEY;on=t>=b-.04;col=(255,196,64) if k else (255,255,255);dr.text((X,y),a,font=F,fill=(*col,255 if on else 140));X+=w+sp
    f=np.array(im).astype(np.float32);al=f[...,3:]/255;return f[...,:3],al,s[...,None]/255
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);u=(xx/W-.5)*2;w_=(yy/H-.5)*2;vig=1-.20*np.clip((u*u*.75+w_*w_*.65)-.35,0,1);rng=np.random.default_rng(1)
gr=[cv2.resize(rng.normal(0,1,(H*2//3,W*2//3)).astype(np.float32),(W,H)) for _ in range(6)];nz=cv2.GaussianBlur(rng.normal(0,1,(H*2,W)).astype(np.float32),(0,0),min(W,H)*.012);nz/=nz.std()
def proc(im,f):
    t=f/FPS;T_=t;t=t if t<27.75 else 27.9 if t<33.25 else t-5.25;x=im
    if 33.5<=t<41:                                   # heat shimmer above the rails
        k=min(1,(t-33.5)/4) if t<39.5 else .5*max(0,min(1,(40.8-t)/.8));o=int(t*H*.35)%H;n=nz[o:o+H];m=np.exp(-((yy/H-(.42 if t<39.5 else .2))/.13)**2);x=cv2.remap(x,xx+n*m*k*H*.0022,yy+np.roll(n,37,1)*m*k*H*.0014,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    x=x.astype(np.float32)/255;b=cv2.GaussianBlur(cv2.resize(np.clip(x-.80,0,1),(W//4,H//4)),(0,0),min(W,H)*.012);x=x+cv2.resize(b,(W,H))*.35
    warm=(1.045,1.0,.94) if t<8.5 or t>=50 else (1.06,1.01,.91) if 33.5<=t<45 else (.97,1.0,1.04) if 14<=t<19 else (1.02,1.0,.98);x=x*np.array(warm[::-1],np.float32)
    x=np.clip(x,0,1.3);x=np.where(x>.9,.9+.1*np.tanh((x-.9)/.1),x);x=np.clip(x,0,1);x=x+.13*(x*x*(3-2*x)-x);g=x.mean(2,keepdims=True);x=g+(x-g)*1.10
    x=x*vig[...,None]+gr[f%6][...,None]*.010
    t=T_
    for i,q in enumerate(C):
        s=q[0][1]-.06;e=min(q[-1][2]+.22,C[i+1][0][1]-.06 if i+1<len(C) else 99)
        if s<=t<e:
            c,al,sh=cap(q,t);y=int(H*(.66 if TALL else .795));R=x[y:y+al.shape[0]];p=min(1,(t-s)/.10);R[:]=R*(1-.62*sh*p);R[:]=R*(1-al*p)+c[...,::-1]/255*al*p
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if only is not None:
        for f in only:
            r=S.run(['ffmpeg','-v','error','-ss',str(f/FPS+.001),'-i',src,'-frames:v','1','-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;cv2.imwrite(f'{out}_{f:04d}.jpg',proc(np.frombuffer(r,np.uint8).reshape(H,W,3),f),[1,92])
    else:
        a=S.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=S.PIPE);b=S.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i',MIX,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],stdin=S.PIPE);f=0
        while True:
            r=a.stdout.read(W*H*3)
            if len(r)<W*H*3:break
            b.stdin.write(proc(np.frombuffer(r,np.uint8).reshape(H,W,3),f).tobytes());f+=1
            if f%200==0:print(f,flush=True)
        b.stdin.close();b.wait();print('frames',f)
