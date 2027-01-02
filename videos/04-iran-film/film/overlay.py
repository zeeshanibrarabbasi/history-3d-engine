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
def draw(c,t,W=1920):
    c.save();c.scale(W/1920,W/1920)
    for s,a,b,x,y in NUMS:
        o=ss(a,a+.18,t)*(1-ss(b-.25,b,t))
        if o>0:text(c,s,x,y,150*(1+.10*(1-ss(a,a+.28,t))),NUM,(255,240,212),o)
    for a,b,s in G:
        if a<=t<b:text(c,s,960,952,60,CAP,(255,255,255),ss(a-.03,a+.08,t))
    for a,b,s in CR:
        o=ss(a,a+.25,t)*(1-ss(b-.2,b,t))
        if o>0:
            f=skia.Font(CAP,26);w=f.measureText(s);c.drawRoundRect(skia.Rect.MakeXYWH(960-w/2-20,1000,w+40,40),20,20,skia.Paint(AntiAlias=True,Color=skia.Color(6,9,16,int(150*o))));text(c,s,960,1029,26,CAP,(232,237,245),o,h=())
    c.restore()
if __name__=='__main__':
    for g in G:print(f'{g[1]-g[0]:.2f} {g[2]}')
