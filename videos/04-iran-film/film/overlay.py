"""Captions, the few numbers, and a small line that names the source of each piece of news."""
import json,skia
J=json.load(open('film/t.json'));T=J['L'];I={x['id']:x for x in T};at=lambda i:I[i]['a'];en=lambda i:I[i]['b']
def wd(i,w,o=0):l=I[i];return l['a']+(l['b']-l['a'])*l['s'].index(w)/len(l['s'])+o
F='/home/claude/history-3d-engine/fonts/';CAP=skia.Typeface.MakeFromFile(F+'InterDisplay-Bold.otf');NUM=skia.Typeface.MakeFromFile(F+'ArchivoBlack-Regular.ttf')
def ss(a,b,x):x=max(0,min(1,(x-a)/(b-a)));return x*x*(3-2*x)
WEAK={'a','an','the','of','to','in','on','at','its','it','and','or','with','by','from','for','their','his','was','were','is','are','that','than','into','no','as','more','about','so','but','there'}
def split(w,mx=34):
    n=len(w);best=[1e9,[w]]
    def rec(i,acc,c):
        if c>=best[0]:return
        if i==n:best[0]=c;best[1]=acc;return
        for j in range(i+1,n+1):
            s=' '.join(w[i:j])
            if len(s)>mx:break
            k=(mx*.72-len(s))**2*.08+6;last=w[j-1].lower()
            if j<n and last.strip('.,?')in WEAK:k+=14
            if j<n and last[-1] in'.?!':k-=12
            elif j<n and last[-1]==',':k-=6
            if j-i==1 and n>1 and last[-1] not in'.?!':k+=9
            rec(j,acc+[w[i:j]],c+k)
    rec(0,[],0);return best[1]
G=[]
SHOW={'hit':'Barely a day into 2027, America and Israel hit Iran.'}
for x in T:
    s=SHOW.get(x['id'],x['s']);w=s.split();parts=[];cur=[]
    for k in w:
        cur.append(k)
        if k[-1] in'.?!':parts.append(cur);cur=[]
    if cur:parts.append(cur)
    ch=[g for p in parts for g in split(p)];q=[len(' '.join(c))+(9 if c[-1][-1] in'.?!' else 4 if c[-1][-1]==',' else 0) for c in ch];t=x['a'];d=(x['b']-x['a']+.12)/sum(q)
    for c,k in zip(ch,q):G.append([t,t+k*d,' '.join(c).rstrip('.,')]);t+=k*d
for a,b in zip(G,G[1:]):
    g=b[0]-a[1]
    if g>0:a[1]=b[0] if g<.55 else a[1]+.45
G[-1][1]+=.6
DG=wd('g1','It can')+.5;SP=wd('g1','sixty')+.35
NUMS=[('15+ HOURS',wd('b2','fifteen')-.1,en('b2')+.2,960,250),('50 / 50',wd('k3','fifty')-.05,wd('k3','maybe')-.05,1420,360),('70 / 30',wd('k3','maybe')+.05,wd('k3','Nobody')-.1,1420,360),('440 kg',at('u1')+.1,en('u1')+.3,960,330),('80 to 100 m',wd('n4','eighty')-.1,en('n4')+.4,1470,330),('60 m',SP-.1,at('g2')-.1,1480,420),('$90',wd('r5','ninety')-.1,en('r5')+.35,480,330)]
CR=[(at('hit'),en('hit')+.2,'Source: AP'),(at('ask'),en('ask')+.1,'31 December, Mar-a-Lago. Source: AP, Yahoo News'),(at('dec'),en('dec')+.2,'Source: Axios, citing a US official'),
(at('two'),at('teh')-.1,'Source: The Washington Post'),(at('teh'),en('qom')+.2,'Explosions reported by Iranian state media. Source: The Washington Post, AP'),(at('b1'),en('b1')+.1,'Source: The War Zone'),(at('b2'),en('b2')+.3,'Source: Axios, citing a US defense official'),
(at('c1'),en('c2')+.2,'Farsi Island. Source: US Central Command, CBS News'),(at('m1'),en('m1')+.2,'GBU-43/B MOAB. First use: Afghanistan, 2017. Source: Ynet'),(at('k1'),en('k1')+.2,'Source: CBS News, Reuters'),(at('k2'),en('k2')+.2,'Ali Khamenei, killed 28 February 2026'),(at('k3'),en('k3')+.3,'Trump to The New York Times. Death not confirmed'),
(at('p1'),en('p2')+.2,'Source: Axios'),(at('p3'),en('p3')+.1,'Source: Axios, The Jerusalem Post'),(at('p4'),en('p4')+.1,'Source: Axios'),(at('p5'),en('p5')+.3,'Our estimate, from the reported 15-hour flight'),(at('w1'),en('w1')+.2,'Trump statement, 1 January'),(at('w2'),en('w2')+.2,'Underlying intelligence not released as of 2 January'),
(at('u1'),en('u2')+.2,'IAEA estimate, mid-2025. Canisters are an illustration'),(at('u3'),en('u3')+.2,'June 2025'),(at('u4'),en('u4')+.2,'Rafael Grossi, IAEA. Source: Latin Times, EFE'),(at('u6'),en('u6')+.1,'Source: CNN'),
(at('n2'),en('n2')+.2,'Kuh-e Kolang Gaz La. Real terrain and satellite data: NASA'),(at('n3'),en('n3')+.2,'Source: Institute for Science and International Security'),(at('n4'),en('n4')+.3,'Satellite-based estimate. Source: CSIS. Inside view is an illustration'),(at('g1'),en('g2')+.3,'GBU-57, reported depth about 60 m. Source: CSIS'),(at('g4'),en('g4')+.2,'Source: Institute for Science and International Security'),(at('g5'),wd('g5','But hours')-.1,'Reported by Channel 12 (Israel). Not confirmed'),(wd('g5','But hours'),en('g5')+.3,'Trump to Fox News, via CNN'),
(at('r2'),wd('r2','Saudi')-.1,'Source: Israeli military (IDF)'),(wd('r2','Saudi'),en('r2')+.2,'Source: Saudi and Kuwaiti defence ministries'),(at('r4'),wd('r4','In December')-.1,'Share of seaborne trade before the war. Source: AP'),(wd('r4','In December'),en('r4')+.2,'16 to 17 December. Source: Reuters, Al Jazeera'),(at('r5'),en('r5')+.4,'Brent crude, 31 December. Source: NewsBase'),
(at('y2'),en('y2')+.2,'Pakistan, Turkey, Egypt, Saudi Arabia, Qatar. Source: AP'),(at('y3'),en('y3')+.2,'Source: Axios')]
def text(c,s,x,y,z,tf,col,a,h=((9,.75),(3,.6))):
    f=skia.Font(tf,z);f.setEdging(skia.Font.Edging.kAntiAlias);f.setSubpixel(True);w=f.measureText(s);b=skia.TextBlob.MakeFromString(s,f);x=min(x,1830-w/2) if z>70 else x
    for r,k in h:c.drawTextBlob(b,x-w/2,y,skia.Paint(AntiAlias=True,Color=skia.Color(4,6,12,int(255*a*k)),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r)))
    c.drawTextBlob(b,x-w/2,y,skia.Paint(AntiAlias=True,Color=skia.Color(*col,int(255*a))));return w
import math
GOLD=(255,206,120);KEY={'these are not fireworks','the mother of all bombs','fifteen hours','nobody has confirmed it','ten bombs','nothing imminent','under granite'}
def num(c,s,x,y,z,t,a,b,o):
    """a number with weight: metal gradient, long soft shadow, letters that rise out of a slit, a line that draws itself, and a count"""
    import re
    m=re.match(r'^(\$?)(\d+)( m| kg|\+ HOURS|)$',s)
    if m:k=ss(a,a+.75,t);k=1-(1-min(1,(t-a)/.8))**3 if t<a+.8 else 1;v=int(round(int(m[2])*k));s2=f'{m[1]}{v}{m[3]}'
    else:s2=s
    f=skia.Font(NUM,z);f.setSubpixel(True);f.setEdging(skia.Font.Edging.kAntiAlias);w=f.measureText(s);x=min(x,1830-w/2);x0=x-w/2
    up=(1-(1-min(1,max(0,(t-a)/.42)))**4);yy=y+z*.95*(1-up);c.save();c.clipRect(skia.Rect.MakeLTRB(x0-90,y-z*1.2,x0+w+90,y+z*.42));
    bl=skia.TextBlob.MakeFromString(s2,f);cx=x0+(w-f.measureText(s2))/2
    for r,dx,dy,k in((34,0,16,.55),(14,0,10,.55),(3,0,4,.6)):c.drawTextBlob(bl,cx+dx,yy+dy,skia.Paint(AntiAlias=True,Color=skia.Color(3,5,10,int(255*o*k)),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r)))
    g=skia.GradientShader.MakeLinear([skia.Point(0,yy-z*.74),skia.Point(0,yy)],[skia.Color(255,250,236),skia.Color(255,232,188),skia.Color(226,160,84)],[0,.5,1]);p=skia.Paint(AntiAlias=True,Shader=g);p.setAlphaf(o);c.drawTextBlob(bl,cx,yy,p);c.restore()
    l=ss(a+.18,a+.75,t)*(1-.0);c.drawRect(skia.Rect.MakeXYWH(x-w/2*l,y+z*(.31 if 'g' in s else .20),w*l,5),skia.Paint(AntiAlias=True,Color=skia.Color(*GOLD,int(255*o))))
def cap(c,s,t,a):
    o=ss(a-.03,a+.10,t);f=skia.Font(CAP,62);f.setSubpixel(True);f.setEdging(skia.Font.Edging.kAntiAlias);w=f.measureText(s);x=960-w/2;y=952+7*(1-o);b=skia.TextBlob.MakeFromString(s,f)
    for r,dy,k in((26,8,.50),(9,5,.65),(2.5,2,.6)):c.drawTextBlob(b,x,y+dy,skia.Paint(AntiAlias=True,Color=skia.Color(3,5,10,int(255*o*k)),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r)))
    q=s.lower();k=next((k for k in KEY if k in q),None)
    if not k:c.drawTextBlob(b,x,y,skia.Paint(AntiAlias=True,Color=skia.Color(255,255,255,int(255*o))));return
    i=q.index(k);X=x
    for part,col in((s[:i],(255,255,255)),(s[i:i+len(k)],GOLD),(s[i+len(k):],(255,255,255))):
        if part:c.drawString(part,X,y,f,skia.Paint(AntiAlias=True,Color=skia.Color(*col,int(255*o))));X+=f.measureText(part)
# ---- the name of the channel
IN0,IN1=3.62,5.95;OUT0=en('e2')+1.55;END=J['D']
def spaced(c,s,x,y,z,tr,paint,tf=NUM,light=None):
    f=skia.Font(tf,z);f.setSubpixel(True);f.setEdging(skia.Font.Edging.kAntiAlias);W=[f.measureText(k) for k in s];w=sum(W)+tr*(len(s)-1);X=x-w/2
    for k,q in zip(s,W):c.drawString(k,X,y,f,paint);X+=q+tr
    return w
def brand(c,x,y,z,t,o,sweep=None):
    """DIPLOMATIC in white, EDIT in gold between two fine lines. Swap for the real logo in logo()"""
    k=1-(1-min(1,max(0,t/.55)))**4;tr=z*(.06+.42*(1-k))
    for r,a in((30,.6),(8,.6)):spaced(c,'DIPLOMATIC',x,y+8,z,tr,skia.Paint(AntiAlias=True,Color=skia.Color(0,0,0,int(255*o*a)),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r)))
    g=skia.GradientShader.MakeLinear([skia.Point(0,y-z*.75),skia.Point(0,y)],[skia.Color(255,255,255),skia.Color(206,214,228)]);p=skia.Paint(AntiAlias=True,Shader=g);p.setAlphaf(o);w=spaced(c,'DIPLOMATIC',x,y,z,tr,p)
    if sweep is not None and 0<sweep<1:
        X=x-w/2-200+(w+400)*sweep;p=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kPlus,Shader=skia.GradientShader.MakeLinear([skia.Point(X-130,y-60),skia.Point(X+130,y)],[skia.Color(255,190,90,0),skia.Color(255,214,140,int(230*o)),skia.Color(255,190,90,0)]));spaced(c,'DIPLOMATIC',x,y,z,tr,p)
    e=ss(.18,.60,t);z2=z*.50;spaced(c,'EDIT',x,y+z*.80,z2,z2*.55,skia.Paint(AntiAlias=True,Color=skia.Color(*GOLD,int(255*o*e))));l=(w/2-z*1.55)*e
    for d in(-1,1):X=x+d*(z*1.55);c.drawRect(skia.Rect.MakeLTRB(min(X,X+d*l),y+z*.60,max(X,X+d*l),y+z*.60+4),skia.Paint(AntiAlias=True,Color=skia.Color(*GOLD,int(230*o*e))))
def shade(c,k,cx=960,cy=540):
    c.drawRect(skia.Rect.MakeWH(1920,1080),skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(cx,cy),1150,[skia.Color(8,9,14,int(200*k)),skia.Color(2,3,6,int(250*k))])))
def pill(c,x,y,w,h,col,a):c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),h/2,h/2,skia.Paint(AntiAlias=True,Color=skia.Color(*col,int(255*a))))
def outro(c,t):
    q=t-OUT0
    if q<0:return
    o=ss(0,.6,q)*(1-ss(END-.8,END-.15,t));shade(c,.80*o);brand(c,960,300,132,q-.25,o*ss(.2,.5,q),(q-1.1)/1.1)
    a=ss(.9,1.3,q)*o;pr=math.exp(-((q-2.6)/.10)**2);sub=ss(2.6,2.72,q);W,H=430,104;S=(.86+.14*ss(.9,1.3,q))*(1-.07*pr)
    c.save();c.translate(840,530);c.scale(S,S);col=tuple(int(p*(1-sub)+r*sub) for p,r in zip((214,28,28),(58,62,70)));pill(c,-W/2,-H/2+8,W,H,(0,0,0),.35*a);pill(c,-W/2,-H/2,W,H,col,a);f=skia.Font(CAP,48);s='SUBSCRIBED' if sub>.5 else 'SUBSCRIBE';c.drawString(s,-f.measureText(s)/2,17,f,skia.Paint(AntiAlias=True,Color=skia.Color(255,255,255,int(255*a))));c.restore()
    b=ss(1.2,1.6,q)*o;lk=ss(3.5,3.62,q);pl=math.exp(-((q-3.5)/.11)**2)
    c.save();c.translate(1145,530);c.scale(1-.12*pl,1-.12*pl);c.drawCircle(0,0,52,skia.Paint(AntiAlias=True,Color=skia.Color(*[int(p*(1-lk)+r*lk) for p,r in zip((40,44,54),GOLD)],int(255*b))));P=skia.Path();P.moveTo(-9,22);P.lineTo(-9,-3);P.lineTo(3,-27);P.cubicTo(13,-27,13,-16,8,-6);P.lineTo(23,-6);P.cubicTo(30,-5,29,4,26,8);P.cubicTo(27,13,25,16,22,18);P.cubicTo(20,22,17,23,12,23);P.close();c.drawPath(P,skia.Paint(AntiAlias=True,Color=skia.Color(*((255,255,255) if lk<.5 else (30,24,12)),int(255*b))));c.drawRoundRect(skia.Rect.MakeXYWH(-26,-4,12,27),3,3,skia.Paint(AntiAlias=True,Color=skia.Color(*((255,255,255) if lk<.5 else (30,24,12)),int(255*b))));c.restore()
    d=ss(1.6,2.2,q)*o;f=skia.Font(CAP,30);f2=skia.Font(CAP,30);s1='Powered by ';s2='Ace Media';w=f.measureText(s1)+f2.measureText(s2);x=1860-w;c.drawString(s1,x,1030,f,skia.Paint(AntiAlias=True,Color=skia.Color(190,198,212,int(215*d))));c.drawString(s2,x+f.measureText(s1),1030,f2,skia.Paint(AntiAlias=True,Color=skia.Color(255,255,255,int(255*d))))
def intro(c,t):
    if not IN0-.25<t<IN1+.1:return
    k=ss(IN0-.25,IN0+.25,t)*(1-ss(IN1-.35,IN1+.05,t));q=t-IN0;shade(c,.86*k);o=ss(0,.12,q)*(1-ss(IN1-.38,IN1-.05,t));z=1+.035*q+.9*ss(IN1-.45,IN1+.05,t)**2
    if o>0:c.save();c.translate(960,540);c.scale(z,z);c.translate(-960,-540);brand(c,960,548,172,q,o,(q-.55)/.95);c.restore()
def draw(c,t,W=1920):
    c.save();c.scale(W/1920,W/1920);intro(c,t);outro(c,t)
    for s,a,b,x,y in NUMS:
        o=ss(a,a+.10,t)*(1-ss(b-.22,b,t))
        if o>0:num(c,s,x,y,158,t,a,b,o)
    for a,b,s in G:
        if a<=t<b and not(a<OUT0 and t>OUT0+.2):cap(c,s,t,a)
    for a,b,s in CR:
        o=ss(a,a+.25,t)*(1-ss(b-.2,b,t))
        if o>0:
            f=skia.Font(CAP,27);w=f.measureText(s);c.drawRoundRect(skia.Rect.MakeXYWH(960-w/2-22,1000,w+44,42),21,21,skia.Paint(AntiAlias=True,Color=skia.Color(6,9,16,int(165*o))));c.drawCircle(960-w/2-8,1021,0,skia.Paint());text(c,s,960,1030,27,CAP,(232,237,245),o,h=())
    c.restore()
if __name__=='__main__':
    for g in G:print(f'{g[1]-g[0]:.2f} {g[2]}')
