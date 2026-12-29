import skia,numpy as np,math,json,sys,random,subprocess,glob
W,H,FPS=1920,1080,24
T=json.load(open('out/t.json'));S=[a for a,b,_ in T];E_=[b for a,b,_ in T];DUR=E_[-1]+1.6
def ff(p):return skia.Typeface.MakeFromFile('fonts/'+p)
CAP=ff('InterDisplay-Bold.otf');NUM=ff('ArchivoBlack-Regular.ttf')
def cl(x,a=0,b=1):return max(a,min(b,x))
def ss(a,b,x):
    x=cl((x-a)/(b-a));return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*t
def hexc(h):return tuple(int(h[i:i+2],16) for i in(1,3,5))
def mix(a,b,t):return tuple(lerp(p,q,t) for p,q in zip(a,b))
def col(c,a=1):return skia.Color(int(cl(c[0],0,255)),int(cl(c[1],0,255)),int(cl(c[2],0,255)),int(255*cl(a)))
def P(x,y,z=0):return((x-y)*.8,(x+y)*.42-z)
def path(pts,close=True):
    p=skia.Path();p.addPoly([skia.Point(*q) for q in pts],close);return p
fillp=skia.Paint(AntiAlias=True);ink=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=.55,Color=col(hexc('#2b1710'),.55),StrokeJoin=skia.Paint.kRound_Join)
bp=skia.Paint(AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,3))
def poly(c,pts,cc,a=1,line=True):
    p=path(pts);fillp.setColor(col(cc,a));c.drawPath(p,fillp)
    if line:c.drawPath(p,ink)
def box(c,x,y,w,d,h,cc,z=0,roof=None,line=True):
    a=P(x-w/2,y-d/2,z+h);b=P(x+w/2,y-d/2,z+h);e=P(x+w/2,y+d/2,z+h);f=P(x-w/2,y+d/2,z+h)
    b0=P(x+w/2,y-d/2,z);e0=P(x+w/2,y+d/2,z);f0=P(x-w/2,y+d/2,z)
    poly(c,[f,e,e0,f0],mix(cc,(70,40,38),.30),1,line)
    poly(c,[b,e,e0,b0],mix(cc,(50,28,40),.55),1,line)
    poly(c,[a,b,e,f],roof or mix(cc,(255,240,205),.25),1,line)
def gable(c,x,y,w,d,h,cc,rc,z=0):
    box(c,x,y,w,d,h,cc,z);r=h*.0+w*.38
    a=P(x-w/2,y-d/2,z+h);b=P(x+w/2,y-d/2,z+h);e=P(x+w/2,y+d/2,z+h);f=P(x-w/2,y+d/2,z+h)
    r1=P(x,y-d/2,z+h+r);r2=P(x,y+d/2,z+h+r)
    poly(c,[a,r1,r2,f],mix(rc,(255,220,170),.15));poly(c,[f,e,r2],mix(cc,(70,40,38),.22));poly(c,[b,r1,r2,e],mix(rc,(50,20,30),.35))
R=random.Random(7)
def blob(rx,ry,n=70,j=.05,seed=1):
    r=random.Random(seed);ph=[r.uniform(0,6.28) for _ in range(5)]
    o=[]
    for i in range(n):
        t=2*math.pi*i/n;k=1+sum(j/(m+1)*math.sin((m+2)*t+ph[m]) for m in range(5));o.append((rx*k*math.cos(t),ry*k*math.sin(t)))
    return o
ISL=blob(185,270,90,.06,3);WAL=[(x*.86,y*.88) for x,y in ISL[::2]]
def coastx(y):return 700+26*math.sin(y/90)+14*math.sin(y/37+1)
def mainland(off=0):
    pts=[(coastx(y)-off,y) for y in range(-1500,1501,25)];return pts+[(3200,1500),(3200,-1500)]
def inside(x,y,k):return (x/(185*k))**2+(y/(270*k))**2<1
OCH=['#e2c08a','#d9b179','#ecd2a2','#cfa26c','#e6c79a'];ROOF=['#b5552f','#a1452a','#c2683a']
city=[]
for gx in range(-150,151,27):
    for gy in range(-230,231,27):
        x=gx+R.uniform(-4,4);y=gy+R.uniform(-4,4)
        if inside(x,y,.73) and not(abs(x+20)<38 and abs(y+30)<46):city.append((x,y,R.uniform(15,21),R.uniform(15,21),R.uniform(12,34),hexc(R.choice(OCH)),R.random()<.35,hexc(R.choice(ROOF))))
old=[]
for gx in range(765,960,31):
    for gy in range(-330,-55,31):
        old.append((gx+R.uniform(-5,5),gy+R.uniform(-5,5),R.uniform(17,23),R.uniform(17,23),R.uniform(14,30),hexc(R.choice(OCH)),R.random()<.5,hexc(R.choice(ROOF)),R.random()))
modern=[]
def tomb(y,q):return None
MC=['#f2ece0','#e8ddcb','#dfe4e6','#f5e3c8','#d9c7b2']
army=[]
for bx in range(4):
    for by in range(3):
        for i in range(7):
            for j in range(9):army.append((775+bx*62+i*7.2,75+by*92+j*8.2,bx,R.random()))
waves=[(R.uniform(-1300,1300),R.uniform(-900,900),R.uniform(8,26),R.uniform(0,6.28)) for _ in range(1500)]
stones=[(R.uniform(0,1),R.choice(old),R.uniform(-24,24),R.uniform(4,9)) for _ in range(190)]
dust=[(R.uniform(0,1),R.uniform(-1,1),R.uniform(.4,1),R.uniform(0,6.28)) for _ in range(90)]
CW=26
def half(x,q):   # half width of road/tombolo at x
    u=cl((x-170)/(530));base=CW+3*math.sin(x/17)+2*math.sin(x/7.3)
    return base+q*(95+150*u**1.6+110*(1-u)**3+14*math.sin(x/60))
for x in np.arange(-150,880,25):
    for y in np.arange(-330,331,25):
        X=x+R.uniform(-5,5);Y=y+R.uniform(-5,5)
        ok=inside(X,Y,.86) or (150<X<710 and abs(Y)<half(X,1)*.88) or (X>715)
        if ok and abs(Y)>9 and R.random()<.86:modern.append((X,Y,R.uniform(13,19),R.uniform(13,19),R.choice([10,14,18,24,34]) ,hexc(R.choice(MC)),R.random(),R.random()<.16))
KEY=[(0,(0,-6,2.55)),(1.2,(10,0,2.35)),(4.6,(285,140,1.2)),(S[1]+.1,(320,170,1.25)),(S[1]+1.9,(620,420,1.95)),(E_[1]-.4,(600,415,2.1)),(S[2]+.3,(800,300,2.0)),(E_[2]-.3,(690,290,1.75)),(S[3]+.5,(440,240,1.8)),(E_[3],(230,120,1.9)),(S[4]+.1,(150,62,2.6)),(E_[4],(130,52,2.85)),(S[5]+1.6,(290,140,1.3)),(E_[5]-.3,(285,140,1.12)),(S[6]+.6,(260,130,1.1)),(DUR,(250,120,.98))]
def cam(t):
    for (a,A),(b,B) in zip(KEY,KEY[1:]):
        if t<=b:
            u=cl((t-a)/(b-a));u=u*u*(3-2*u);return tuple(lerp(p,q,u) for p,q in zip(A,B))
    return KEY[-1][1]
def man(c,x,y,ph,cc,spear=True,carry=False,walk=0):
    bob=abs(math.sin(walk*7+ph*6))*1.2;px,py=P(x,y,bob)
    st=skia.Paint(AntiAlias=True,Color=col((50,30,26)),StrokeWidth=1.1,Style=skia.Paint.kStroke_Style);s=math.sin(walk*7+ph*6)*1.7
    c.drawLine(px,py-4,px-1.2+s,py,st);c.drawLine(px,py-4,px+1.2-s,py,st)
    fillp.setColor(col(cc));c.drawRoundRect(skia.Rect.MakeLTRB(px-2,py-10,px+2,py-3.4),1.4,1.4,fillp)
    fillp.setColor(col(hexc('#c98f5c')));c.drawCircle(px,py-11.6,1.7,fillp)
    if spear:
        fillp.setColor(col(hexc('#c8902f')));c.drawArc(skia.Rect.MakeLTRB(px-2.1,py-14,px+2.1,py-9.8),180,180,True,fillp)
        st.setStrokeWidth(.6);c.drawLine(px+2.4,py-1,px+2.4,py-25,st)
        fillp.setColor(col(hexc('#d9a23c')));c.drawCircle(px-1.4,py-6.4,2.5,fillp);st.setStrokeWidth(.4);c.drawCircle(px-1.4,py-6.4,2.5,st)
    if carry:
        fillp.setColor(col(hexc('#d9bd92')));r=skia.Rect.MakeLTRB(px-3.4,py-17.4,px+3.4,py-13);c.drawRect(r,fillp);c.drawRect(r,ink)
def ship(c,x,y,t,cc,sc=1):
    px,py=P(x,y);py+=math.sin(t*1.6+x)*1.3;c.save();c.translate(px,py);c.scale(sc,sc);c.rotate(math.sin(t*1.2+y)*2)
    st=skia.Paint(AntiAlias=True,Color=col((225,235,225),.35),StrokeWidth=1.6,Style=skia.Paint.kStroke_Style);c.drawLine(-30,5,34,5,st)
    p=skia.Path();p.moveTo(-26,-5);p.quadTo(-31,-14,-25,-17);p.quadTo(-25,-7,-14,-5);p.lineTo(20,-5);p.lineTo(31,-1);p.quadTo(14,6,-14,5);p.quadTo(-24,3,-26,-5);p.close()
    fillp.setColor(col(hexc('#6b3a22')));c.drawPath(p,fillp);c.drawPath(p,ink)
    o=skia.Paint(AntiAlias=True,Color=col(hexc('#e2c795')),StrokeWidth=.8,Style=skia.Paint.kStroke_Style);a=math.sin(t*4)*3
    for i in range(-13,20,3):c.drawLine(i,1,i-3+a,8,o)
    m=skia.Paint(AntiAlias=True,Color=col((60,34,22)),StrokeWidth=1.4,Style=skia.Paint.kStroke_Style);c.drawLine(0,-5,0,-37,m)
    s=skia.Path();s.moveTo(-14,-35);s.lineTo(14,-35);s.quadTo(19,-23,13,-11);s.lineTo(-13,-11);s.quadTo(-8,-23,-14,-35);s.close();fillp.setColor(col(cc));c.drawPath(s,fillp);c.drawPath(s,ink);c.restore()
def tower(c,x,y,t):
    for k,(w,h) in enumerate([(26,30),(22,28),(18,24)]):
        z=5+sum([30,28][:k]);box(c,x,y,w,w,h,hexc('#8a5a36'),z)
        a=P(x-w*.18,y+w/2,z+h*.72);b=P(x+w*.18,y+w/2,z+h*.72);e=P(x+w*.18,y+w/2,z+h*.35);f=P(x-w*.18,y+w/2,z+h*.35);poly(c,[a,b,e,f],(38,20,16))
    q=P(x,y,87);m=skia.Paint(AntiAlias=True,Color=col((50,30,20)),StrokeWidth=1.3,Style=skia.Paint.kStroke_Style);c.drawLine(q[0],q[1],q[0],q[1]-20,m)
    p=skia.Path();p.moveTo(q[0],q[1]-20);p.quadTo(q[0]+9,q[1]-24+2*math.sin(t*6),q[0]+18,q[1]-18+2*math.sin(t*6+1));p.lineTo(q[0]+17,q[1]-10+2*math.sin(t*6+1));p.quadTo(q[0]+8,q[1]-13,q[0],q[1]-9);p.close();fillp.setColor(col(hexc('#b8261c')));c.drawPath(p,fillp)
def words():
    o=[]
    for a,b,l in T:
        ws=l.split();ch=[];cur=[]
        for w in ws:
            cur.append(w)
            if (len(cur)>=4 and w not in('an','on','its','a','the','of','to')) or w[-1] in '.,':(ch[-1].extend(cur) if len(cur)==1 and ch and ch[-1][-1][-1] not in '.,' else ch.append(cur));cur=[]
        if cur:
            if len(cur)==1 and ch and len(ch[-1])<6 and ch[-1][-1][-1] not in '.,':ch[-1]+=cur
            else:ch.append(cur)
        tot=sum(len(' '.join(x))+2 for x in ch);t=a
        for x in ch:
            d=(b-a)*(len(' '.join(x))+2)/tot;o.append((t,t+d,' '.join(x)));t+=d
    return o
CAPS=words()
def text(c,s,x,y,size,tf,cc,a=1,sp=0):
    f=skia.Font(tf,size);f.setEdging(skia.Font.Edging.kAntiAlias);w=f.measureText(s);bl=skia.TextBlob.MakeFromString(s,f)
    c.drawTextBlob(bl,x-w/2,y,skia.Paint(AntiAlias=True,Color=col((14,10,12),a*.8),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,7)))
    c.drawTextBlob(bl,x-w/2,y,skia.Paint(AntiAlias=True,Color=col(cc,a)))
def frame(c,t):
    cx,cy,z=cam(t)
    br=ss(S[4]+.75,S[4]+1.6,t)            # breach
    sh=(1-ss(S[4]+.8,S[4]+1.9,t))*ss(S[4]+.7,S[4]+.8,t)*7
    p=ss(S[2]+1.9,S[2]+3.6,t)*.22+ss(S[3]-.1,E_[3]+.1,t)*.78
    q=ss(S[5]+2.6,E_[5]-.2,t);md=cl((t-(E_[5]-1.3))/2.6);dem=cl((t-S[2]-.1)/3.0)
    cyc=ss(S[5]+2.4,S[5]+3,t)*(1-ss(E_[5]-1.0,E_[5]-.2,t));night=cyc*(.5+.5*math.sin(t*9));day=ss(E_[5]-1.6,E_[5]+.4,t)
    deep=mix(hexc('#0f4a58'),hexc('#1b7f98'),day);mid=mix(hexc('#1d6b70'),hexc('#35a6b0'),day);shal=mix(hexc('#46a095'),hexc('#7fd3c6'),day);sand=hexc('#dcb877');land=mix(hexc('#c89b5e'),hexc('#cdb98a'),day)
    c.clear(col(deep));c.save();c.translate(W/2+sh*math.sin(t*71),H/2+sh*math.cos(t*57));c.scale(z,z);c.translate(-cx,-cy)
    def grow(pts,k):return[(x*k,y*k) for x,y in pts]
    pu=math.sin(t*1.5)*.012
    for k,cc,a in((1.34,mid,.55),(1.2+pu,mid,1),(1.09+pu,shal,1)):poly(c,[P(*r) for r in grow(ISL,k)],cc,a,False)
    for o,cc,a in((130,mid,.55),(80,mid,1),(34+pu*400,shal,1)):poly(c,[P(*r) for r in mainland(o)],cc,a,False)
    wp=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.1,StrokeCap=skia.Paint.kRound_Cap)
    vw,vh=W/2/z+40,H/2/z+40
    for x,y,l,ph in waves:
        X=(x+t*7+1300)%2600-1300+cx*.0;a=.5+.5*math.sin(t*1.3+ph)
        if abs(X-cx)<vw and abs(y-cy)<vh and a>.15:
            wp.setColor(col((190,232,222),a*.33));b=skia.Path();b.moveTo(X-l/2,y);b.quadTo(X-l/4,y-3,X,y);b.quadTo(X+l/4,y+3,X+l/2,y);c.drawPath(b,wp)
    foam=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=3.2+math.sin(t*1.7),Color=col((240,246,232),.75),StrokeJoin=skia.Paint.kRound_Join)
    # shapes
    def strip(x0,q,extra=0):
        xs=np.arange(x0,741,10);return[P(x,-half(x,q)-extra) for x in xs]+[P(x,half(x,q)+extra) for x in xs[::-1]]
    x0=lerp(705,160,p)
    ml=path([P(*r) for r in mainland()]);il=path([P(*r) for r in ISL])
    if p>0:
        poly(c,strip(x0-8,q,22),shal,.9,False);sp=path(strip(x0,q));c.drawPath(sp,foam)
    c.drawPath(ml,foam);c.drawPath(il,foam)
    poly(c,[(a,b+9) for a,b in [P(*r) for r in ISL]],hexc('#8a5f3c'),1,False)
    fillp.setColor(col(mix(land,sand,.4)));c.drawPath(il,fillp);c.drawPath(il,ink)
    if p>0:
        rc=mix(hexc('#a98a63'),mix(sand,land,ss(.3,.9,q)),ss(.05,.5,q))
        if q<.3:poly(c,[(a,b+7) for a,b in strip(x0,q)],hexc('#6d4c35'),1-q*3,False)
        poly(c,strip(x0,q),rc,1,q<.05)
        rr=random.Random(5)
        for i in range(260):
            x=rr.uniform(170,720);y=rr.uniform(-.95,.95)*CW;s=rr.uniform(2,5);k=rr.uniform(-25,18)
            if x>x0+4 and q<.6:
                a=P(x,y);fillp.setColor(col(tuple(v+k for v in(176,146,108)),1-q*1.6));c.drawRect(skia.Rect.MakeXYWH(a[0],a[1],s*1.5,s*.8),fillp)
    fillp.setColor(col(land));c.drawPath(ml,fillp)
    if p>0:
        if day>0:poly(c,[P(-90,-6),P(2600,-6),P(2600,6),P(-90,6)],(120,112,108),day,False)
    # land texture
    rr=random.Random(9)
    for i in range(420):
        x=rr.uniform(745,1500);y=rr.uniform(-800,800);a=P(x,y)
        if abs(a[0]-cx)<vw and abs(a[1]-cy)<vh:
            fillp.setColor(col(hexc('#7d7a45') if i%3 else hexc('#a87f4a'),.8));r=2+i%4;c.drawOval(skia.Rect.MakeXYWH(a[0],a[1]-r,r*2.6,r*1.6),fillp)
    O=[]
    old_a=1-ss(E_[5]-2.2,E_[5]-.9,t)   # ancient fades
    if old_a>0:
        for x,y,w,d,h,cc,g,rf in city:
            hh=h*old_a;hit=x>95 and abs(y)<60
            if hit:hh*=1-.75*br
            if hh>1.5:O.append((x+y,(lambda c,x=x,y=y,w=w,d=d,hh=hh,cc=cc,g=g,rf=rf,hit=hit:gable(c,x,y,w,d,hh,cc,rf) if g and old_a>.8 and not(hit and br>.05) else box(c,x,y,w,d,hh,cc))))
        def temple(c):
            box(c,-20,-30,64,82,6,hexc('#efe0c0'));
            for yy in range(-66,8,12):
                box(c,8,yy,5,5,24,hexc('#f6ead0'),6)
            box(c,-22,-30,46,66,24,hexc('#d8b98a'),6)
            for xx in range(-46,10,11):box(c,xx,5,5,5,24,hexc('#f6ead0'),6)
            gable(c,-20,-30,60,78,4,hexc('#f3e6cb'),hexc('#b04a2c'),30)
        if old_a>.6:O.append((-20,temple))
        n=len(WAL)
        for i in range(n):
            a=WAL[i];b=WAL[(i+1)%n];mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
            f=1.0
            if mx>0 and abs(my)<42:f=1-.86*br
            h=38*f*old_a
            if h<2:continue
            def seg(c,a=a,b=b,h=h,f=f):
                l=math.hypot(*a) ;ia=(a[0]*.945,a[1]*.955);ib=(b[0]*.945,b[1]*.955);cc=hexc('#dcb67d')
                nx,ny=(a[0]+b[0]),(a[1]+b[1])
                lit=.12 if ny/270>nx/185 else .42
                front=nx/185+ny/270>0
                e,g=(a,b) if front else (ia,ib)
                poly(c,[P(*e,h),P(*g,h),P(*g,0),P(*e,0)],mix(cc,(60,32,38),lit if front else .5))
                poly(c,[P(*a,h),P(*b,h),P(*ib,h),P(*ia,h)],mix(cc,(255,240,205),.3))
                if f>.9:
                    for u in(.12,.37,.62,.87):box(c,lerp(a[0],b[0],u),lerp(a[1],b[1],u),4.5,4.5,6,cc,h)
            O.append((mx*1.0+my*1.0+(8 if mx+my>0 else -8),seg))
            if i%4==0 and f>.9:O.append((a[0]+a[1]+(10 if a[0]+a[1]>0 else -6),lambda c,a=a,h=h:(box(c,a[0]*.98,a[1]*.98,22,22,h+15,hexc('#e3c08a')),[box(c,a[0]*.98+i_,a[1]*.98+j_,5,5,6,hexc('#e3c08a'),h+15) for i_ in(-8,8) for j_ in(-8,8)])))
    for x,y,w,d,h,cc,g,rf,ph in old:
        k=1-ss(ph*.6,ph*.6+.35,dem);hh=h*k*old_a
        if hh>1:O.append((x+y,lambda c,x=x,y=y,w=w,d=d,hh=hh,cc=cc,g=g,rf=rf,k=k:gable(c,x,y,w,d,hh,cc,rf) if g and k>.97 else box(c,x,y,w,d,hh,cc)))
    arr=ss(S[1]+.2,E_[1]-.9,t);wk=t if arr<1 else 0
    if S[1]-.2<t<E_[5]-1.5:
        off=(1-arr)*330;fa=1-ss(S[5]+2.2,S[5]+3,t)
        if fa>0:
            for x,y,b,ph in army:
                X=x+off;a=P(X,y)
                if abs(a[0]-cx)<vw and abs(a[1]-cy)<vh:O.append((X+y,lambda c,X=X,y=y,ph=ph:man(c,X,y,ph,hexc('#a8261d'),walk=wk)))
    if 0.02<p and t<S[5]+2.4:
        nw=46
        for i in range(nw):
            u=(i/nw+t*.10)%1;side=-1 if i%2 else 1
            X=lerp(x0+12,760,1-u if side>0 else u);y=side*(9+(i*7)%9)
            if t<S[4]+.6:O.append((X+y,lambda c,X=X,y=y,i=i,side=side:man(c,X,y,i*.37,hexc(['#9c7a4d','#7f6a58','#b08a58'][i%3]),False,side>0,t)))
            else:O.append((X-40+y,lambda c,X=X,y=y,i=i:man(c,max(150,X),y,i*.37,hexc('#a8261d'),True,False,t)))
    if t>S[3]+1.2 and t<S[5]+2.6:
        tx=max(x0+26,206)
        O.append((tx-13,lambda c:tower(c,tx,-14,t)));O.append((tx+15,lambda c:tower(c,tx+2,14,t)))
    if t<S[5]+2.6:
        for x,y,cc in((255,-190,'#7a2d86'),(330,150,'#7a2d86'),(120,345,'#7a2d86'),(-260,40,'#7a2d86'),(420,-240,'#7a2d86')):
            O.append((x+y,lambda c,x=x,y=y,cc=cc:ship(c,x+math.sin(t*.25+y)*16,y+t*2.2,t,hexc(cc),1.05)))
    if md>0:
        for x,y,w,d,h,cc,ph,tree in modern:
            k=ss(ph*.6,ph*.6+.3,md)
            if k>0:
                if tree:O.append((x+y,lambda c,x=x,y=y,k=k:(fillp.setColor(col(hexc('#3f6b3c'))),c.drawCircle(P(x,y,8)[0],P(x,y,8)[1],8*k,fillp),fillp.setColor(col(hexc('#5f8f4c'))),c.drawCircle(P(x,y,11)[0]-1.5,P(x,y,11)[1],5*k,fillp))))
                else:O.append((x+y,lambda c,x=x,y=y,w=w,d=d,h=h,k=k,cc=cc:mbox(c,x,y,w,d,h*k,cc)))
    O.sort(key=lambda r:r[0])
    for _,f in O:f(c)
    # flying stones
    for st,o,dy,s in stones:
        tt=(t-(S[2]+.7+st*(E_[3]-S[2]-1.3)))/1.0
        if 0<tt<1:
            tx=max(x0-6,175);X=lerp(o[0],tx,tt);Y=lerp(o[1],dy,tt);Z=math.sin(math.pi*tt)*130+4;a=P(X,Y,Z);c.save();c.translate(*a);c.rotate(tt*500+st*300)
            r=skia.Rect.MakeLTRB(-s,-s*.7,s,s*.7);fillp.setColor(col(hexc('#d9b780')));c.drawRect(r,fillp);c.drawRect(r,ink);c.restore()
        elif 1<=tt<1.6:
            k=(tt-1)/.6;a=P(max(x0-6,175),dy)
            for m in range(5):
                an=-math.pi*(m+.5)/5;fillp.setColor(col((235,246,240),(1-k)*.9));c.drawCircle(a[0]+math.cos(an)*24*k,a[1]+math.sin(an)*30*k+20*k*k,2.8*(1-k)+.8,fillp)
    def puff(cx_,cy_,k,R0,n,cc,a0):
        for i in range(n):
            u,v,w,ph=dust[i];d=R0*(k**.5)*w*(.25+.75*abs(v));bp.setColor(col(cc,a0*(1-k)*w));c.drawCircle(cx_+math.cos(ph)*d,cy_-abs(math.sin(ph))*d*.75-k*16,(6+16*k)*w,bp)
    if 0<dem<1:
        for i,o in enumerate(old):
            k=(dem-o[8]*.6)/.4
            if 0<k<1:a=P(o[0],o[1]);puff(a[0],a[1],k,20,7,(222,196,152),.55)
    k=(t-S[4]-.78)/2.3
    if 0<k<1:a=P(155,5,12);puff(a[0],a[1],k,95,90,(226,200,158),.8)
    # number line
    u=ss(2.3,3.7,t)*(1-ss(E_[0]+.1,E_[0]+.5,t))
    if u>0:
        a=P(200,60);b=P(690,60);e=(lerp(a[0],b[0],u),lerp(a[1],b[1],u));l=skia.Paint(AntiAlias=True,Color=col((255,244,214)),StrokeWidth=3,Style=skia.Paint.kStroke_Style,PathEffect=skia.DashPathEffect.Make([12,7],0));c.drawLine(*a,*e,l);fillp.setColor(col((255,244,214)));c.drawCircle(*a,5,fillp);c.drawCircle(*e,5,fillp)
    c.restore()
    # grade
    g=skia.Paint();g.setShader(skia.GradientShader.MakeLinear([skia.Point(0,0),skia.Point(W,H)],[col((255,150,70),.20*(1-day)),col((40,20,80),.22*(1-day))]));c.drawRect(skia.Rect.MakeWH(W,H),g)
    if night>0:c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Color=col((10,16,52),night*.42)))
    v=skia.Paint();v.setShader(skia.GradientShader.MakeRadial(skia.Point(W/2,H/2),W*.62,[col((0,0,0),0),col((10,5,14),.55-.25*day)],[.55,1]));c.drawRect(skia.Rect.MakeWH(W,H),v)
    def big(s,a,b,x,y,size=128):
        o=ss(a,a+.18,t)*(1-ss(b-.25,b,t))
        if o>0:text(c,s,x,y,size*(1+.12*(1-ss(a,a+.25,t))),NUM,(255,240,208),o)
    big('½ mile',3.0,E_[0]+.45,1330,600);big('332 BC',S[1]+.05,S[1]+1.9,330,520);big('7 months',S[4]+.05,E_[4]+.25,1590,190,112)
    if t>S[5]+4.4:
        yr=int(2300*ss(S[5]+4.4,E_[5]-.3,t)/10)*10;big(f'{yr:,} years',S[5]+4.4,E_[5]+.3,1420,230)
    for a,b,s in CAPS:
        if a<=t<b:text(c,s.rstrip('.,'),W/2,H-92,66,CAP,(255,255,255),ss(a-.01,a+.08,t))
def mbox(c,x,y,w,d,h,cc):
    box(c,x,y,w,d,h,cc)
    if h>9:
        fillp.setColor(col((92,104,120),.75))
        for zz in np.arange(5,h-2,6):
            for u in(-.28,.05,.38):
                a=P(x+w*u,y+d/2,zz);c.drawRect(skia.Rect.MakeXYWH(a[0]-1,a[1]-2,2,2.6),fillp)
if __name__=='__main__':
    s=skia.Surface(W,H)
    if sys.argv[1]=='still':
        for t in map(float,sys.argv[2:]):
            with s as c:frame(c,t)
            s.makeImageSnapshot().save(f'out/s_{t:05.1f}.png',skia.kPNG)
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]);N=int(DUR*FPS);a,b=N*i//n,N*(i+1)//n
        pr=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgba -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p out/p{i}.mp4',shell=True,stdin=subprocess.PIPE)
        for f in range(a,b):
            with s as c:frame(c,f/FPS)
            pr.stdin.write(s.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType).tobytes())
        pr.stdin.close();pr.wait()
