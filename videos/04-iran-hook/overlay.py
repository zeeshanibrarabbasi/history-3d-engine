"""Captions, two numbers, small source line."""
import json,skia
T=json.load(open('t.json'));A=[x['a'] for x in T];B=[x['b'] for x in T]
F='/home/claude/history-3d-engine/fonts/';CAP=skia.Typeface.MakeFromFile(F+'InterDisplay-Bold.otf');NUM=skia.Typeface.MakeFromFile(F+'ArchivoBlack-Regular.ttf')
def ss(a,b,x):x=max(0,min(1,(x-a)/(b-a)));return x*x*(3-2*x)
P={0:['Barely a day into the new year,','America and Israel hit Iran'],3:['And Mashhad, aiming for','the supreme leader himself'],4:['Bombers flew more than','fifteen hours, from America'],5:['Then, on an island','in the Strait of Hormuz,','came the mother of all bombs'],6:['But Trump says one more target','is highly likely'],7:['This mountain'],8:['Its tunnels may lie','a hundred metres down'],9:["America's best bunker buster",'reaches about sixty'],10:['So what is down there?'],11:['And why does nobody','outside Iran know?'],1:['Tehran'],2:['Isfahan']}
G=[]
for i in range(12):
    L=P[i];n=[len(x)+2 for x in L];t=A[i];d=(B[i]-A[i]+.1)/sum(n)
    for x,k in zip(L,n):G.append([t,t+k*d,x]);t+=k*d
for g,h in zip(G,G[1:]):
    if 0<h[0]-g[1]<.6:g[1]=h[0]
    elif h[0]-g[1]>=.6:g[1]+=.45
G[-1][1]+=.5
NUMS=[('100 m',A[8]+1.45,B[8]+.15),('60 m',B[9]-.55,B[9]+1.0)]
CR=[(.5,A[1]-.1,'Source: AP'),(A[1],A[3]-.1,'Explosions reported by Iranian state media. Source: The Washington Post'),(A[3],A[4]-.25,'Source: CBS News, citing US officials'),(A[4]-.1,A[5]-.2,'Source: Axios'),(A[5],A[6]-.5,'Source: US Central Command (CENTCOM)'),(A[6]-.2,A[7]-.05,'Source: Trump to Fox News, via CNN'),(A[7]+.1,A[8]-.1,'Pickaxe Mountain, near Natanz'),(A[8],A[9]-.1,'Satellite-based estimate: 80 to 100 m. Source: CSIS'),(A[9],A[10]-.1,'GBU-57, reported depth. Source: CSIS'),(A[10],A[11]-.1,'Inside view is an illustration'),(A[11],B[11]+.45,'Iran has reportedly never answered IAEA requests for access. Source: CSIS')]
def text(c,s,x,y,z,tf,col,a,al='c',h=((9,.75),(3,.6))):
    f=skia.Font(tf,z);f.setEdging(skia.Font.Edging.kAntiAlias);f.setSubpixel(True);w=f.measureText(s);b=skia.TextBlob.MakeFromString(s,f);x=x-w/2 if al=='c' else x
    for r,k in h:c.drawTextBlob(b,x,y,skia.Paint(AntiAlias=True,Color=skia.Color(4,6,12,int(255*a*k)),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r)))
    c.drawTextBlob(b,x,y,skia.Paint(AntiAlias=True,Color=skia.Color(*col,int(255*a))))
def draw(c,t,W=1920):
    c.save();c.scale(W/1920,W/1920)
    for s,a,b in NUMS:
        o=ss(a,a+.18,t)*(1-ss(b-.25,b,t))
        if o>0:text(c,s,1500,440,170*(1+.10*(1-ss(a,a+.28,t))),NUM,(255,240,212),o)
    for a,b,s in G:
        if a<=t<b:text(c,s,960,956,62,CAP,(255,255,255),ss(a-.03,a+.08,t))
    for a,b,s in CR:
        o=ss(a,a+.25,t)*(1-ss(b-.2,b,t))
        if o>0:
            f=skia.Font(CAP,27);w=f.measureText(s);c.drawRoundRect(skia.Rect.MakeXYWH(960-w/2-20,1002,w+40,40),20,20,skia.Paint(AntiAlias=True,Color=skia.Color(6,9,16,int(150*o))));text(c,s,960,1031,27,CAP,(232,237,245),o,h=())
    c.restore()
