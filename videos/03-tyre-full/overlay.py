"""Captions, the few numbers, . Nothing else is written on screen."""
import json,math,random,skia
T=json.load(open('videos/03-tyre-full/timing.json'));A=[x['a'] for x in T];B=[x['b'] for x in T];DUR=B[-1]+6.2
CAP=skia.Typeface.MakeFromFile('fonts/InterDisplay-Bold.otf');NUM=skia.Typeface.MakeFromFile('fonts/ArchivoBlack-Regular.ttf')
def ss(a,b,x):x=max(0,min(1,(x-a)/(b-a)));return x*x*(3-2*x)
WEAK={'a','an','the','of','to','in','on','at','its','it','and','or','with','by','from','for','their','his','was','were','is','are','that','than','into','no','as'}
def split(w):
    n=len(w)
    if n<=5:return [w]
    k=math.ceil(n/4.6);best=None
    def rec(i,left,acc,cost):
        nonlocal best
        if left==1:
            m=n-i
            if m<2 or m>7:return
            cost+=(m-n/k)**2
            if best is None or cost<best[0]:best=(cost,acc+[w[i:]])
            return
        for m in range(2,8):
            j=i+m
            if j>n-2:break
            rec(j,left-1,acc+[w[i:j]],cost+(m-n/k)**2+(6 if w[j-1].lower() in WEAK else 0))
    rec(0,k,[],0);return best[1] if best else [w]
def groups():
    o=[]
    for x in T:
        cl,cur=[],[]
        for k in x['v'].split():
            cur.append(k)
            if k[-1] in '.?!' or (k[-1]==',' and len(cur)>1):cl.append(cur);cur=[]
        if cur:cl.append(cur)
        ch=[g for c in cl for g in split(c)];W=[len(' '.join(c))+(8 if c[-1][-1] in '.?!' else 4 if c[-1][-1]==',' else 0) for c in ch];t=x['a'];q=(x['b']-x['a']+.12)/sum(W)
        for c,k in zip(ch,W):o.append((t,t+k*q,' '.join(c).rstrip('.,')));t+=k*q
    return o
G=groups()
def at(i,w,off=-.15):
    v=T[i]['v'];return A[i]+(B[i]-A[i])*v.index(w)/len(v)+off
NUMS=[(n,at(i,w),at(i,w)+d) for n,i,w,d in(('7 months',2,'seven',2.2),('13 years',3,'thirteen',2.6),('332 BC',5,'Then',2.9),('18 feet',20,'Eighteen',2.4),('200+',29,'More than',2.4),('13 warships',39,'thirteen',2.6),('3 days',48,'three days',2.6),('30,000',52,'thirty thousand',2.8),('2,000 years',59,'two thousand',2.4))]
def text(c,s,x,y,z,tf,col,a,halo=(8,6,8)):
    f=skia.Font(tf,z);f.setEdging(skia.Font.Edging.kAntiAlias);w=f.measureText(s);b=skia.TextBlob.MakeFromString(s,f)
    for r,k in((9,.75),(3,.6)):c.drawTextBlob(b,x-w/2,y,skia.Paint(AntiAlias=True,Color=skia.Color(*halo,int(255*a*k)),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r)))
    c.drawTextBlob(b,x-w/2,y,skia.Paint(AntiAlias=True,Color=skia.Color(*col,int(255*a))))
def draw(c,t,W=1920):
    c.save();c.scale(W/1920,W/1920);
    for s,a,b in NUMS:
        o=ss(a,a+.2,t)*(1-ss(b-.3,b,t))
        if o>0:text(c,s,960,215,150*(1+.10*(1-ss(a,a+.3,t))),NUM,(255,240,208),o)
    for a,b,s in G:
        if a<=t<b:
            text(c,s,960,1002,60,CAP,(255,255,255),ss(a-.02,a+.07,t),(8,6,8))
    c.restore()
