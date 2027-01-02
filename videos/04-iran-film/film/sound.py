"""Film sound: voice on top; explosions built in layers with the delay of distance; rooms and air; music by chapter."""
import json,os,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
SR=48000;J=json.load(open('film/t.json'));T={x['id']:x for x in J['L']};D=J['D'];N=int(D*SR);at=lambda i:T[i]['a'];en=lambda i:T[i]['b']
def wd(i,w,o=0):l=T[i];return l['a']+(l['b']-l['a'])*l['s'].index(w)/len(l['s'])+o
rng=np.random.default_rng(4);db=lambda g:10**(g/20)
def flt(x,f,k,o=2):return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def noise(s):return rng.standard_normal((len(s) if hasattr(s,'__len__') else int(s*SR),2))
def brown(s):x=flt(np.cumsum(noise(s),0)*.02,18,'high');return x/np.abs(x).max()
def tl(s):return np.arange(int(s*SR))/SR
def env(t,a,d):return (1-np.exp(-t/a))*np.exp(-t/d)
def ir(s,d,lp,pre=.012):
    t=tl(s);x=noise(s)*np.exp(-t/d)[:,None];x=flt(x,lp,'low');x=flt(x,70,'high');n=int(pre*SR);x=np.vstack([np.zeros((n,2)),x]);return x/np.sqrt((x**2).sum(0))
HALL=ir(4.2,1.15,3800);OPEN=ir(6.0,1.7,1500,.05);ROOM=ir(1.2,.28,5000)
def rev(x,h,w):
    if x.ndim==1:x=np.stack([x,x],1)
    y=np.stack([fftconvolve(x[:,c],h[:,c]) for c in(0,1)],1);z=np.zeros_like(y);z[:len(x)]=x;return z+y*w
def norm(x,p=1.):return x/np.abs(x).max()*p
L=os.path.expanduser('~/ve_kit/node_modules/@fastmotion/sfx/');S={s['id']:s for s in json.load(open(L+'sounds.json'))['sounds']}
def load(f,ss=0,dur=None):return np.frombuffer(subprocess.run(['ffmpeg','-v','error']+(['-ss',str(ss)] if ss else [])+(['-t',str(dur)] if dur else [])+['-i',f,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
def lib(i):return load(L+S[i]['file']),S[i]['sync']['at']
FX=np.zeros((N,2));AIR=np.zeros((N,2))
def put(x,t,g=0,at_=0,bus=None,pan=0):
    x=np.stack([x,x],1) if x.ndim==1 else x;bus=FX if bus is None else bus;i=int((t-at_)*SR);x=x*db(g)*np.array([min(1,1-pan),min(1,1+pan)])
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];bus[i:i+len(x)]+=x
def boom(size=1.,far=0.,tail=5.):
    """crack, body, chest, rolling tail, falling grit. far = 0 near .. 1 on the horizon"""
    s=tail+3;t=tl(s);f=24+62*np.exp(-t/.11)+10*np.exp(-t/.5);sub=np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.004+.03*far,.55*size+.25);sub=np.tanh(sub*2.6)*.9
    f2=38+110*np.exp(-t/.05);kn=np.tanh(np.sin(2*np.pi*np.cumsum(f2)/SR)*env(t,.002,.16)*3)
    body=flt(flt(noise(s),40,'high'),420-230*far,'low')*env(t,.006+.05*far,.50*size+.2)[:,None];body=np.tanh(norm(body)*3.2)
    mid=flt(noise(s),[350,2100-900*far],'band')*(env(t,.002,.10)+.35*env(t,.02,.55))[:,None];mid=norm(mid)
    w=np.interp(t,np.linspace(0,s,int(s*5)),.45+.75*rng.random(int(s*5)));roll=flt(brown(s),170-60*far,'low')*(w*(1-np.exp(-t/.25))*np.exp(-t/(tail*.42)))[:,None];roll=norm(roll)
    g=np.zeros((len(t),2));
    for _ in range(int(240*size*(1-far))):
        a=.25+rng.exponential(.9);i=int(a*SR);n=int(rng.uniform(.004,.03)*SR)
        if i+n<len(g):p=rng.uniform(-.8,.8);g[i:i+n]+=(rng.standard_normal(n)*np.hanning(n)*np.exp(-a*.7))[:,None]*[1-max(0,p),1+min(0,p)]
    g=flt(g,[500,5200],'band')*.5
    x=sub[:,None]*1.0+kn[:,None]*.8*(1-.6*far)+body*.85+mid*.55*(1-.75*far)+roll*.75+g*.30
    return norm(rev(x,OPEN,.55+.35*far))
def suck(s=1.1):
    t=tl(s);x=flt(noise(s),[180,2600],'band')*((t/s)**4)[:,None];return norm(x)
def whoosh(s=1.5,pk=.62,lo=90,hi=1100,sub=.5):
    """deep layered pass: air, low push, and a soft tail. peaks at pk*s"""
    t=tl(s);u=t/s;e=np.where(u<pk,(u/pk)**2.6,np.exp(-(u-pk)/(1-pk)*3.4));n=noise(s);a=flt(n,[lo,hi],'band');b=flt(noise(s),[hi*.9,hi*3.2],'band')*(e**2.2)[:,None]*.30;p=np.sin(2*np.pi*np.cumsum(44+38*e)/SR)*e*sub;pan=np.linspace(-.5,.5,len(t));x=(norm(a)*e[:,None]+b+p[:,None])*np.stack([1-np.maximum(0,pan),1+np.minimum(0,pan)],1);return norm(rev(x,HALL,.22)),pk*s
def jet(s,pk,w=.9):
    t=tl(s);d=(t-pk)/w;e=1/(1+d*d);dop=1-.16*np.tanh(d*1.6);x=flt(noise(s),[60,700],'band')*.9+flt(noise(s),[700,3000],'band')*(e**1.6)[:,None]*.5;ph=2*np.pi*np.cumsum(96*dop)/SR;h=sum(np.sin(ph*k)/k for k in(1,2,3))*.16;return norm((norm(x)+h[:,None])*e[:,None])
def bed(x,a,b,g,fi=1.,fo=1.):
    n=int((b-a)*SR);y=np.tile(x,(n//len(x)+1,1))[:n].copy();i=int(fi*SR);o=int(fo*SR);y[:i]*=np.linspace(0,1,i)[:,None]**2;y[-o:]*=np.linspace(1,0,o)[:,None]**2;put(y,a,g,bus=AIR)
def loopn(s,lo,hi,sw=.3,per=5.):
    t=tl(s);x=norm(flt(noise(s),[lo,hi],'band'));return x*(1-sw+sw*np.sin(2*np.pi*t/per)+0)[:,None]
def hum(s,f=50):t=tl(s);x=sum(np.sin(2*np.pi*f*k*t+k)/k**1.3 for k in(1,2,3,5));return np.stack([x,x],1)/2.2
# --------------------------- the opening
TBm=2.02
bed(loopn(6,120,900,.15,3.1),0,6.0,-31,.05,.9)                    # the city
for a,p in((.05,-.4),(.34,.3),(.62,-.1),(.95,.5),(1.2,-.5),(1.48,.1)):   # crackling bursts, heard late and far
    b=flt(boom(.28,.75,1.2),900,'low');put(norm(b),a+.16,-22,pan=p)
    c=np.zeros((int(.9*SR),2))
    for _ in range(60):i=int(rng.uniform(.0,.8)*SR);n=int(.006*SR);c[i:i+n]+=rng.standard_normal((n,1))*np.hanning(n)[:,None]*np.exp(-i/SR*2.5)
    put(norm(flt(c,[1200,5000],'band')),a+.26,-31,pan=p)
put(suck(1.3),TBm+.02,-20,1.3)
put(boom(1.5,.0,6.5),TBm+.32,-1.0);x,_=lib('cinematic-thunder-massive');put(norm(x),TBm+.36,-9);x,o=lib('boom-drop-strong');put(norm(x),TBm+.33,-7)
put(norm(flt(noise(3.2),[2000,6000],'band')*np.exp(-tl(3.2)/.5)[:,None]),TBm+.42,-27)     # glass and dust
# the seconds after: a second far blast, debris coming down, car alarms, a siren that starts to climb
put(flt(boom(.9,.5,5),900,'low'),TBm+1.35,-11,pan=.45)
for k in range(26):
    n=int(.05*SR);x=flt(rng.standard_normal((n,2)),[250+rng.uniform(0,900),2600],'band')*np.exp(-np.arange(n)/SR/.011)[:,None];put(norm(rev(x,OPEN,.25)),TBm+.85+abs(rng.normal(0,1.))*1.0,-27-rng.uniform(0,8),pan=rng.uniform(-.8,.8))
t=tl(3.4);al=np.sin(2*np.pi*np.cumsum(np.where((t*3.1)%1<.5,760,980))/SR)*(.5+.5*np.sign(np.sin(2*np.pi*3.1*t)))*np.minimum(1,t/.5)*np.minimum(1,(3.4-t)/.9);put(norm(flt(rev(al,OPEN,.9),1500,'low')),TBm+.75,-33,pan=-.5)
t=tl(3.9);f=300+330*np.minimum(1,t/2.6)**1.4;si=np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/SR))*np.minimum(1,t/1.0)*np.minimum(1,(3.9-t)/1.);put(norm(flt(rev(si,OPEN,1.2),1100,'low')),TBm+1.0,-28,pan=.35)
# the name of the channel: a low rise into one deep, clean hit
IN=3.62;x,p=whoosh(1.3,.72,60,620,.7);put(x,IN+.34,-15,p);x,oo=lib('cinematic-slam-big');put(norm(flt(rev(x,HALL,.5),1500,'low')),IN+.36,-7,oo);x,oo=lib('bass-sub-drop-long');put(norm(x),IN+.38,-11,oo)
# strikes on the map: far booms, each different, just behind the picture
def hit(t,g=-13,size=.6,far=.45,pan=0):put(boom(size,far,2.6),t+.03,g,pan=pan)
q=en('hit');x,p=whoosh(1.6,.6,80,800);put(x,at('hit')-.15+.25,-15,p)
for k,(o,g,pa) in enumerate(((1.15,-15,.1),(1.0,-16,-.2),(.9,-15,0),(.8,-17,.3),(.6,-16,-.35))):hit(q-o,g,.5+.06*k,.5,pa)
# the stage: shutters, a room that listens, then the lights go out
for n in range(26):
    a=at('ask')-.1+rng.uniform(0,5.9);x,o=lib(['mechanical-shutter-light','mechanical-shutter-heavy'][n%2]);put(norm(rev(x,ROOM,.5)),a,-29+rng.uniform(-3,2),o,pan=rng.uniform(-.7,.7))
bed(loopn(5,150,700,.1,2.3),at('ask')-.25,at('q1'),-35);x,o=lib('mechanical-switch-heavy');put(norm(rev(x,HALL,1.0)),at('dec')+.15,-13,o)
for k,i in enumerate(('q1','q2','q3')):x,o=lib(['cinematic-drum-big','cinematic-drum-massive','cinematic-slam-massive'][k]);put(norm(flt(rev(x,HALL,.4),1800,'low')),at(i)-.11,-9+k*1.5,o)
put(boom(.5,.6,2),at('q2')+.37,-17);x,o=lib('riser-4s-soft');put(norm(flt(x,1500,'low')),at('two')-.15,-17,o)
# the night
x,p=whoosh(1.7,.62,70,700);put(x,at('two')-.02,-14,p);hit(at('two')+1.9,-9,.9,.3)
for i,o,g in(('teh',.25,-10),('isf',.2,-11),('qom',.25,-12)):
    x,p=whoosh(.95,.6,110+rng.uniform(0,60),900+rng.uniform(0,500),.4);put(x,at(i)-.02,-16,p);hit(at(i)+o,g,.75+.1*rng.random(),.35,pan={'teh':-.2,'isf':.15,'qom':0}[i])
for o in(1.1,1.7,2.1):hit(at('qom')+o,-17,.5,.65,rng.uniform(-.5,.5))
DR_=en('c2')+1.0
# bombers: a hum from far away that grows, passes, and stays as wind
B1,B2=at('b1'),at('b2');e=tl(B2-B1+3.2);g=(e/e[-1])**2;r=flt(noise(e),[55,420],'band')[:len(e)];put(norm(r*g[:,None]),B1-.2,-15,bus=AIR);put(jet(4.6,2.1,.75),B2-.9,-6.5);put(jet(3.6,1.6,.6),B2+1.1,-10,pan=.3);put(jet(3.2,1.3,.9),B2+2.5,-13,pan=-.4)
bed(loopn(6,45,330,.22,2.7),B1+1.2,en('b2')+1.0,-19,2.6,1.4);bed(hum(5,58),B2-.8,at('c1')+1.0,-31,1.,1.)
x,p=whoosh(2.2,.55,60,700,.7);put(x,at('b1')+1.4,-17,p);x,p=whoosh(1.9,.5,75,820,.6);put(x,at('c1')-.35,-12,p)
def radio(d,seed):g=np.random.default_rng(seed);t=tl(d);syl=np.repeat(g.uniform(0,1,int(d*7)+2)>.28,int(SR/7)+1)[:len(t)]*1.;syl=flt(syl,18,'low');f0=118+20*flt(np.repeat(g.uniform(-1,1,int(d*7)+2),int(SR/7)+1)[:len(t)],6,'low');v=np.sign(np.sin(2*np.pi*np.cumsum(f0)/SR))*.6+g.standard_normal(len(t))*.5;v=flt(v,[420,2300],'band')*syl+g.standard_normal(len(t))*.02;return norm(np.tanh(flt(v,[500,2500],'band')*3))
put(radio(1.5,3),B2-1.9,-35,pan=-.3);put(radio(1.2,8),at('c1')+2.4,-35,pan=.3)
bed(loopn(6,90,620,.25,4.),B2-.3,DR_+.2,-20,1.2,.15)
# transport plane: four propellers, the door, the red hold, the slide
a,b=at('c1')-.4,at('c2')+1.3;t=tl(b-a);pr=sum(np.sign(np.sin(2*np.pi*f*t+f))*.0+np.sin(2*np.pi*f*t)*.6+np.sin(4*np.pi*f*t+1)*.3 for f in(67.5,68.1,68.9,69.6))*(.75+.25*np.sin(2*np.pi*17*t));e=np.minimum(1,t/1.8)*np.minimum(1,(b-a-t)/.9);put(norm(np.stack([pr,np.roll(pr,90)],1)+flt(noise(t),[120,900],'band')[:len(t)]*.35)*e[:,None],a,-11,bus=AIR)
o=wd('c1','opened');m=np.sin(2*np.pi*np.cumsum(92+26*np.minimum(1,tl(1.7)/.5))/SR)*np.minimum(1,tl(1.7)/.2)*np.minimum(1,(1.7-tl(1.7))/.15);put(norm(rev(np.tanh(m*2)*.6,ROOM,.5)),o-.45,-23);x,oo=lib('mechanical-lock-heavy');put(norm(rev(x,ROOM,.8)),o-.5,-13,oo);x,oo=lib('impact-heavy-firm');put(norm(rev(x,HALL,.5)),en('c1')+.28,-11,oo)
x,oo=lib('mechanical-slider-heavy');put(norm(rev(x,ROOM,.5)),at('c2')+.25,-11,oo);x,oo=lib('mechanical-ratchet-heavy');put(norm(rev(x,ROOM,.5)),at('c2')-.1,-17,oo)
BM=en('c2')+2.45
# the fall: cloth tearing at the release, air that climbs for five seconds, a falling tone, a pulse that quickens, then nothing
x,p=whoosh(1.4,.45,120,1400,.7);put(x,at('c2')+.55,-13,p)
a=at('c2')+.5;s=BM-a-.02;t=tl(s);u=t/s;n1=norm(flt(noise(t),[90,700],'band')[:len(t)]);n2=norm(flt(noise(t),[600,2400],'band')[:len(t)]);n3=norm(flt(noise(t),[1800,5200],'band')[:len(t)]);fl=(.82+.18*np.sin(2*np.pi*np.cumsum(6+13*u)/SR))[:,None]
put((n1*(.25+.75*u**1.3)[:,None]+n2*(u**2.2)[:,None]*.7+n3*(u**4)[:,None]*.22)*fl*np.minimum(1,t/.5)[:,None]*np.minimum(1,(s-t)/.05)[:,None],a,-7.5)
f=1250*np.exp(-u*1.05);w=(np.sin(2*np.pi*np.cumsum(f)/SR)+.35*np.sin(2*np.pi*np.cumsum(f*1.007)/SR))*(u**1.6)*np.minimum(1,(s-t)/.05);put(norm(rev(w,OPEN,.25)[:len(t)]),a,-24)
g0=DR_;k=0;dt=.36
while g0<BM-.12:x,oo=lib('impact-deep-soft');put(norm(flt(x,260,'low')),g0,-15+k*1.1,oo);g0+=dt;dt*=.80;k+=1
x,p=whoosh(1.0,.6,90,1100,.8);put(x,DR_+.05,-10,p)
# light, a held breath, then the sound arrives
put(norm(np.sin(2*np.pi*5200*tl(1.9))[:,None]*np.ones((1,2))*env(tl(1.9),.05,.6)[:,None]),BM+.02,-41)
put(suck(.30),BM+.37,-27,.30);put(boom(2.1,.0,8.5),BM+.38,1.5);x,_=lib('cinematic-thunder-massive');put(norm(x[:,::-1]),BM+.5,-5);x,oo=lib('boom-drop-strong');put(norm(x),BM+.39,-3);x,oo=lib('cinematic-slam-massive');put(norm(flt(x,1400,'low')),BM+.40,-6)
put(boom(1.1,.7,6),BM+1.25,-10,pan=-.4);put(boom(.9,.85,6),BM+2.2,-13,pan=.45)               # the echo off the coast
x=flt(noise(3.2),[80,900],'band')*env(tl(3.2),.35,.9)[:,None];put(norm(x),BM+1.0,-12)             # the wave goes by
bed(loopn(7,90,520,.45,6.2),BM+1.5,at('m1')+2,-24,1.5,1.5)
x,p=whoosh(2.0,.6,60,620,.6);put(x,wd('m2','That')+1.0,-16,p);hit(wd('m2','Mashhad'),-7,1.1,.2)
# the seat
bed(hum(5,48),at('k1')-.3,at('p0'),-38);bed(loopn(5,70,380,.3,5.),at('k1')-.3,at('p0'),-32)
for o,g in((.17,-9),(.52,-13),(1.12,-15)):put(flt(boom(.8,.55,3),700,'low'),at('k1')+o,g)
for o in(2.42,2.62):put(flt(boom(.7,.7,3),600,'low'),at('k2')+o,-14)
x,oo=lib('foley-wood-slide');put(norm(rev(x,HALL,.9)),at('k2')+1.0,-22,oo)
for k in range(3):x,oo=lib(['mechanical-switch-light','click-rocker-medium','mechanical-latch-light'][k%3]);put(norm(rev(x,HALL,.7)),wd('k3','fifty')+.55+k*1.904,-27,oo)
x,p=whoosh(1.1,.55,80,760,.6);put(x,wd('k2','He was killed')-.05,-18,p);put(boom(1.1,.25,4.5),wd('k2','He was killed')+.57,-6)
for k in range(4):hit(wd('k2','He was killed')+.95+k*.34,-17,.5,.6,rng.uniform(-.4,.4))
for w0,a_,b_ in((.0,at('p2')-.1,wd('p2','In private')-.1),(.0,at('w1')-.2,at('w2')-.2)):
    bed(loopn(5,150,700,.1,2.3),a_,b_,-34,.15,.15);q=a_+.15
    while q<b_-.1:x,o=lib(['mechanical-shutter-light','mechanical-shutter-heavy'][rng.integers(2)]);put(norm(rev(x,ROOM,.5)),q,-27+rng.uniform(-3,2),o,pan=rng.uniform(-.7,.7));q+=rng.uniform(.14,.62)
for a_,d_,pa in((wd('p1',"Israel's"),4.2,-.3),(wd('p4','Saudi'),3.2,.3)):x,p=whoosh(d_,.55,60,520,.5);put(x,a_+d_*.5,-17,p,pan=pa);x,oo=lib('impact-deep-soft');put(norm(x),a_+d_-.1,-15,oo)
# the table
x,p=whoosh(1.5,.6,70,600);put(x,at('p0')-.1,-18,p)
for i,w in(('p1','December'),('p3','On the thirtieth'),('p3','On the thirty-first')):x,oo=lib('foley-wood-touch');put(norm(rev(x,ROOM,.6)),wd(i,w)+.15,-15,oo)
def ring(d):t=tl(d);g=(np.sin(2*np.pi*20*t)>0)*1.;x=(np.sin(2*np.pi*415*t)+.7*np.sin(2*np.pi*498*t)+.25*np.sin(2*np.pi*1240*t))*flt(g,90,'low');return norm(flt(rev(np.tanh(x),ROOM,.9),1900,'low'))
put(ring(1.3),wd('p3','On the thirty-first')+1.0,-27);put(ring(1.1),wd('p4','Saudi')+.1,-27,pan=.3);put(ring(1.3),wd('p4','hours')+.05,-25,pan=.15)
x,oo=lib('foley-paper-slide');put(norm(x),at('p2')+1.2,-22,oo);x,oo=lib('impact-medium-firm');put(norm(rev(x,ROOM,.5)),wd('p3','he decided')+.0,-10,oo)
put(flt(jet(4.5,2.2,1.1),900,'low'),at('p5')-.3,-15);x,oo=lib('foley-card-slide');put(norm(rev(x,ROOM,.5)),at('w2')+.1,-19,oo)
x,oo=lib('mechanical-switch-heavy');put(norm(rev(x,HALL,.9)),en('w3')+.2,-14,oo)
# the store
def room(a,b,g=0):bed(hum(5,50),a,b,-34+g,.3,.3);bed(loopn(6,60,300,.2,4.4),a,b,-30+g,.3,.3)
room(at('u1')-.3,wd('u3','And the trail')+.3);x,oo=lib('cinematic-metal-big');put(norm(flt(rev(x,HALL,.6),1500,'low')),at('u1')-.05,-15,oo)
s0=wd('u2','ten bombs')-1.9
for k in range(10):x,oo=lib('mechanical-switch-heavy' if k%2 else 'mechanical-latch-heavy');put(norm(rev(x,HALL,.9))*(.7+.03*k),s0+k*.21,-16,oo,pan=.4*(1 if k%2 else -1))
hit(wd('u3','Then America')+.35,-8,.9,.3,.25);hit(wd('u3','Then America')+1.45,-8,.9,.3,-.2);b=wd('u3','Then America')+.9;put(flt(boom(1.3,.35,5),520,'low'),b,-4);put(flt(boom(.9,.5,4),420,'low'),b+.75,-9);x=flt(noise(3.5),[900,4200],'band')*env(tl(3.5),.3,.9)[:,None];put(norm(x),b+.2,-27)
c=wd('u3','The doors');t=tl(1.1);put(norm(rev(flt(noise(1.1),[60,500],'band')*(.6+.4*np.sin(2*np.pi*23*t))[:,None],HALL,.5)),c-.1,-17);x,oo=lib('cinematic-metal-massive');put(norm(flt(rev(x,HALL,.5),1700,'low')),c+1.0,-9,oo)
k=wd('u3','And the trail')+.3;x,oo=lib('mechanical-switch-heavy');put(norm(rev(x,HALL,1.2)),k+.02,-10,oo);U4=wd('u4','He cannot')-.15;room(U4,at('u6'));
for n in range(7):x,oo=lib('click-rocker-firm');put(norm(rev(x,HALL,1.)),U4+.2+n*.115,-20,oo)
x,p=whoosh(2.3,.72,55,620,.7);put(x,at('n1')-.1,-12,p)
# the mountain
bed(loopn(8,110,760,.5,6.8),at('u6')+1,at('g3')-.2,-27,2.,.4);x,oo=lib('bass-sub-drop-long');put(norm(x),at('n1')+.15,-9,oo)
X=at('n4')+.3;t=tl(2.4);put(norm(rev(flt(noise(2.4),[40,360],'band')*(env(t,.4,1.)*(.7+.3*np.sin(2*np.pi*13*t)))[:,None],HALL,.5)),X,-11);x,oo=lib('riser-2s-soft');put(norm(flt(x,1600,'low')),X+1.9,-20,oo)
DG=wd('g1','It can')+.5;SP=wd('g1','sixty')+.35;t=tl(1.2);u=t/1.2;put(norm(flt(noise(1.2),[200,1700],'band'))*(u**3)[:,None],DG-1.2,-15);put(boom(1.3,.05,4.5),DG,-3)
s=SP-DG;t=tl(s);put(norm(flt(noise(t),[38,240],'band')[:len(t)]*(.55+.45*np.sign(np.sin(2*np.pi*19*t)))[:,None])*np.minimum(1,(s-t)/.1)[:,None],DG+.1,-10);put(flt(boom(1.1,.3,4),480,'low'),SP,-4);x,oo=lib('impact-deep-soft');put(norm(x),SP,-9,oo)
# doors or soldiers
room(at('g3')-.2,at('g3')+2.2);c=at('g3')+2.2;put(boom(1.4,.0,5),c,-4.5);x=flt(noise(2.6),[70,700],'band')*env(tl(2.6),.12,.7)[:,None];put(norm(rev(x,HALL,.6)),c+.15,-10)
def steps(a,b,g):
    t=a;k=0
    while t<b:n=int(.10*SR);x=flt(rng.standard_normal((n,2)),[90,1100],'band')*np.exp(-np.arange(n)/SR/.022)[:,None];put(norm(rev(x,HALL,.8)),t,g+rng.uniform(-3,1),pan=(-.3,.3,-.1,.15)[k%4]);t+=.145+rng.uniform(-.03,.04);k+=1
steps(wd('g3','Or send')+.1,at('g4')-.1,-24);room(wd('g3','Or send'),at('g4')-.1,-2)
t=tl(at('g5')-at('g4')+.3);r=norm(flt(noise(t),[50,520],'band')[:len(t)]);ch=(np.maximum(0,np.sin(2*np.pi*11.5*t))**3);e=np.exp(-((t-t[-1]*.55)/(t[-1]*.33))**2);put(r*(ch*e)[:,None],at('g4')-.2,-12)
bed(loopn(8,110,700,.5,7.1),at('g5')-.2,at('r1'),-27)
# the answer
def launch():t=tl(3.);e=env(t,.12,1.1);return norm(rev(flt(noise(3.),[70,1300],'band')*e[:,None]+np.sin(2*np.pi*np.cumsum(50+30*np.exp(-t/.4))/SR)[:,None]*e[:,None]*.5,OPEN,.35))
for k in range(5):put(launch(),at('r2')-.4+k*.62,-16-k*.6,pan=rng.uniform(-.5,.5))
for k in range(9):hit(at('r2')+1.9+k*.36,-15 if k%3==0 else -20,.5,.6 if k%3==0 else .8,rng.uniform(-.6,.6))
for w,n,o in(('Saudi',5,1.1),('Kuwait',3,.7)):
    for k in range(n):put(flt(boom(.35,.5,1.6),2400,'low'),wd('r2',w)+o+k*.23,-17,pan=rng.uniform(-.5,.5))
x,p=whoosh(2.1,.6,55,560,.6);put(x,wd('r3','This')-.5,-15,p)
for k in range(8):put(boom(.45+.05*k,.45,2.4),wd('r4','eight')-.07+k*.26,-13,pan=-.5+.14*k)
a=at('r5')-.2;b=at('y1');bed(loopn(7,70,900,.55,5.2),a,b,-20,.4,.5);fire=load('/home/claude/vk/fire/c1.wav');bed(fire/np.abs(fire).max(),a,b,-15,.4,.5);put(flt(boom(.9,.3,4),800,'low'),a+.3,-9)
# calendar, roads, end
x,p=whoosh(1.4,.6,70,560);put(x,at('y1')-.1,-18,p)
x=tl(.03);tk,oo=lib('time-clock') if 'time-clock' in S else lib('mechanical-switch-light')
for i,w in(('y2','On Sunday'),('y3','Washington')):x,oo=lib('foley-wood-touch');put(norm(rev(x,ROOM,.6)),wd(i,w),-15,oo)
x,p=whoosh(1.8,.62,55,600,.7);put(x,at('z1')-.1,-14,p);x,oo=lib('cinematic-slam-big');put(norm(flt(rev(x,HALL,.6),1300,'low')),at('z2')-.1,-10,oo);room(at('z2')-.1,at('z3')-.1);steps(at('z3'),at('z4')-.1,-23)
c=at('z4')+.1;t=tl(1.7);put(norm(rev(flt(noise(1.7),[60,480],'band')*(.6+.4*np.sin(2*np.pi*21*t))[:,None],HALL,.5)),c,-16);x,oo=lib('cinematic-metal-big');put(norm(flt(rev(x,HALL,.6),1600,'low')),c+1.7,-14,oo);room(at('z4'),at('e1')-.2)
for k in range(10):x,oo=lib('mechanical-latch-heavy' if k%2 else 'click-rocker-firm');put(norm(rev(x,HALL,.9)),at('z5')+.6+k*.30,-18,oo,pan=.4*(1 if k%2 else -1))
hit(at('e1')+.55,-5,1.1,.15);put(flt(boom(1.,.4,3),700,'low'),wd('e1','You can bomb a l')+.25,-6);x,oo=lib('mechanical-switch-heavy');put(norm(rev(x,HALL,1.)),wd('e1','You can bomb a l')+.95,-12,oo);put(boom(1.4,.05,5),wd('e1','mountain')-.15,-3)
room(at('e2')-.2,en('e2')-.2,1);x,oo=lib('mechanical-switch-heavy');put(norm(rev(x,HALL,1.4)),en('e2')-.15,-11,oo);x,oo=lib('bass-sub-drop-long');put(norm(x),en('e2')+.35,-12,oo)
OUT0=en('e2')+1.55;x,p=whoosh(1.5,.65,60,600,.7);put(x,OUT0+.25,-15,p);x,oo=lib('impact-deep-soft');put(norm(rev(x,HALL,.5)),OUT0+.30,-11,oo);x,oo=lib('click-button-firm');put(norm(x),OUT0+2.6,-19,oo);x,oo=lib('click-tap-firm');put(norm(x),OUT0+3.5,-20,oo)
# --------------------------- music
MU=np.zeros((N,2));M=lambda n:f'music/{n}.mp3'
def cue(f,src,a,b,g=0,fi=1.5,fo=2.):
    x=load(f,src,b-a+.1)[:int((b-a)*SR)];e=np.sqrt((x**2).mean());x=x/e*.1;x=x-.45*flt(x,120,'low');n=len(x);i=min(n,int(fi*SR));o=min(n,int(fo*SR));x[:i]*=np.sin(np.linspace(0,np.pi/2,i))[:,None]**2;x[n-o:]*=np.cos(np.linspace(0,np.pi/2,o))[:,None]**2;put(x,a,g,bus=MU)
cue(M('medusa'),18.2,5.5,at('two')-.2,1,.5,1.6);cue(M('urban-gauntlet'),62,at('two')-.8,DR_+.25,2,1.2,.7)
cue(M('redletter'),25,BM+3.2,at('p0')+.4,1,3.,2.5);cue(M('long-note-three'),8,at('p0')-1.2,at('p3')+5,3,1.5,5.);cue(M('secrets-of-the-schoolyard'),22,at('p2')+1,at('u1')+.2,-1,9.,2.2)
cue(M('gathering-darkness'),62,at('u1')-1.2,at('n1')+.4,2,2.2,2.5);cue(M('devastation-and-revenge'),46,at('n1')-1.2,at('g1')+2.5,0,2.,2.5);cue(M('nerves'),47,at('g1')+.5,at('r1')+.2,1,2.5,2.)
cue(M('stormfront'),158,at('r1')-.9,at('y1')+.2,3,1.2,2.2);cue(M('dark-times'),24,at('y1')-1.4,at('e1')+.3,2,2.2,2.5);cue(M('dark-times'),118,at('e1')-1.4,D,0,2.,2.6)
# --------------------------- mix
v=load('film/vo.wav');V=np.zeros((N,2));V[:min(N,len(v))]=v[:N];V=flt(V,70,'high')
def rms(x,s):n=int(s*SR);c=np.cumsum(np.r_[np.zeros(n//2+1),(x**2).mean(1),np.zeros(n-n//2)]);return np.sqrt(np.maximum(c[n:]-c[:-n],0)/n)[:len(x)]
e=rms(V,.4);V*=.1/np.sqrt((e[e>e.max()*.25]**2).mean());e=rms(V,.10);on=(e>.016).astype(float);k=int(.5*SR);c=np.cumsum(np.r_[np.zeros(k//2),on,np.zeros(k-k//2)]);talk=np.clip((c[k:]-c[:-k])/(.25*SR),0,1)[:N]
V=np.tanh(V*1.5)/1.5
gm=db(-7.5*(1-talk)-14.*talk);gf=db(-0.0*(1-talk)-5.0*talk);ga=db(-2*talk)
MU=MU-(.4*flt(MU,[700,3800],'band',1))*talk[:,None]
# the big moments push the music out of the way
fe=rms(FX,.25);duck=db(-9*np.clip(fe/.16,0,1))
mix=V+MU*(gm*duck)[:,None]+FX*.62*gf[:,None]+AIR*.9*ga[:,None]
i0=int((BM+.0)*SR);i1=int((BM+.365)*SR);g_=np.ones(N);r_=int(.05*SR);g_[i0:i1]=db(-20);g_[i0-r_:i0]=np.linspace(1,db(-20),r_);mix=mix*g_[:,None]
sf.write('film/pre.wav',mix,SR,subtype='FLOAT')
r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i','film/pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;q=json.loads(r[r.rindex('{'):]);g=-14-float(q['input_i'])
subprocess.run(['ffmpeg','-y','-v','error','-i','film/pre.wav','-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.83:attack=4:release=90:level=0,aresample={SR}','-c:a','pcm_s24le','film/mix.wav'],check=True)
m=load('film/mix.wav');print('gain',round(g,1))
L_=lambda x,a,b:round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-6),1)
for n,a,b in(('boom1',2.35,3.3),('after',3.3,5.8),('b1',41.5,46),('b2',46.3,49),('c1',50,54.7),('fall1',56,58),('fall2',58.8,60.2),('hush',BM+.06,BM+.34),('BOOM',BM+.4,BM+1.3),('k1',76,80),('p1',99,104),('end',331,338)):print(n,L_(m,a,b),end=' | ')
