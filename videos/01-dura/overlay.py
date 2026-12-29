"""Captions, the few numbers, and the 1930s pencil plan. Nothing else is written on screen."""
import json,math,random,skia
T=json.load(open('videos/01-dura/timing.json'));A=[x['a'] for x in T];B=[x['b'] for x in T];DUR=B[-1]+2.2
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
NUMS=[('20',A[1]+4.9,A[1]+7.6),('90 m',A[6]+7.4,A[6]+10.4),('AD 256',A[9]+.5,A[9]+3.3),('1 m',A[36]+.1,A[36]+3.4),('40 m',A[39]+2.2,A[39]+4.6),('1920',A[47]+.1,A[47]+2.6)]
def text(c,s,x,y,z,tf,col,a,halo=(8,6,8)):
    f=skia.Font(tf,z);f.setEdging(skia.Font.Edging.kAntiAlias);w=f.measureText(s);b=skia.TextBlob.MakeFromString(s,f)
    for r,k in((9,.75),(3,.6)):c.drawTextBlob(b,x-w/2,y,skia.Paint(AntiAlias=True,Color=skia.Color(*halo,int(255*a*k)),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r)))
    c.drawTextBlob(b,x-w/2,y,skia.Paint(AntiAlias=True,Color=skia.Color(*col,int(255*a))))
def plan(c,t):
    t0,t1=A[22]+2.5,A[23]+3.2;o=ss(t0,t0+.5,t)*(1-ss(t1-.6,t1,t))
    if o<=0:return
    u=(t-t0)/(t1-t0);c.saveLayerAlpha(None,int(255*o));c.clear(skia.Color(214,196,160));r=random.Random(3);z=1+.07*u;c.translate(960,540);c.scale(z,z);c.rotate(-1.2);c.translate(-960,-540)
    for i in range(900):
        x,y,k=r.uniform(-60,1980),r.uniform(-60,1140),r.uniform(1,60)**1.0;c.drawCircle(x,y,k*.5,skia.Paint(AntiAlias=True,Color=skia.Color(120,86,48,r.randint(2,9))))
    p=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=3.4,Color=skia.Color(52,44,40,225),StrokeCap=skia.Paint.kRound_Cap)
    def line(pts,a,b,w=3.4,al=225):
        k=ss(a,b,u)
        if k<=0:return
        L=[math.dist(q,s) for q,s in zip(pts,pts[1:])];d=sum(L)*k;pa=skia.Path();pa.moveTo(*pts[0])
        for (q,s),l in zip(zip(pts,pts[1:]),L):
            e=min(1,d/l) if l else 1;pa.lineTo(q[0]+(s[0]-q[0])*e,q[1]+(s[1]-q[1])*e);d-=l
            if d<=0:break
        p.setStrokeWidth(w);p.setColor(skia.Color(52,44,40,al));c.drawPath(pa,p)
    J=lambda pts,s=2.2:[(x+r.uniform(-s,s),y+r.uniform(-s,s)) for x,y in pts]
    def seg(a,b,n=14):return [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
    line(J(seg((420,140),(420,960))),0,.16,5);line(J(seg((520,140),(520,960))),.03,.19,5)
    for i in range(22):line(J([(422,160+i*37),(518,196+i*37)],1),.10+i*.004,.16+i*.004,1.4,120)
    line(J(seg((300,360),(300,740))+seg((300,740),(640,740))+seg((640,740),(640,360))+seg((640,360),(300,360))),.08,.28,4)
    line(J(seg((1660,470),(660,470),30)),.2,.42,3.6);line(J(seg((1660,610),(660,610),30)),.24,.46,3.6);line(J(seg((140,820),(700,560))),.3,.46,2.4,150);line(J(seg((200,900),(740,620))),.32,.48,2.4,150)
    for i in range(20):
        x,y=790+(i%5)*44+r.uniform(-10,10),500+(i//5)*28+r.uniform(-6,6);an=r.uniform(-.9,.9);line([(x-17*math.cos(an),y-17*math.sin(an)),(x+17*math.cos(an),y+17*math.sin(an))],.46+i*.009,.50+i*.009,7,215)
    line(J([(610,790),(642,800)],1),.66,.69,7,215);line(J([(880+165*math.cos(k*.42),545+112*math.sin(k*.42)) for k in range(16)],3),.74,.9,4.4,170);c.restore()
def draw(c,t,W=1920):
    c.save();c.scale(W/1920,W/1920);plan(c,t)
    for s,a,b in NUMS:
        o=ss(a,a+.2,t)*(1-ss(b-.3,b,t))
        if o>0:text(c,s,960,215,150*(1+.10*(1-ss(a,a+.3,t))),NUM,(255,240,208),o)
    for a,b,s in G:
        if a<=t<b:
            pl=A[22]+2.75<t<A[23]+2.9;text(c,s,960,1002,60,CAP,(44,34,30) if pl else (255,255,255),ss(a-.02,a+.07,t),(226,210,178) if pl else (8,6,8))
    c.restore()
