"""Sound of the full Tyre film: music per chapter, living ambience, effects list."""
import json,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000;V='/home/claude/history-3d-engine/videos/03-tyre-full/';T=json.load(open(V+'timing.json'));A=[x['a'] for x in T];B=[x['b'] for x in T];M=json.load(open(V+'shots.json'));D=M['DUR'];L=M['L'];N=int(D*SR);rng=np.random.default_rng(7)
S_={x['id']:(x['a'],x['e']) for x in L if x['id']!='old'};c=lambda i:S_[i][0];ce=lambda i:S_[i][1]
def mp(t):                                                         # moment of the short film -> all its moments in this one
    return [x['a']+(t-x['o'][0])/(x['o'][1]-x['o'][0])*(x['e']-x['a']) for x in L if x.get('o') and x['o'][0]-.02<=t<=x['o'][1]]
def mpi(a,b):
    r=[]
    for x in L:
        if not x.get('o'):continue
        o0,o1=x['o'];u,v=max(a,o0),min(b,o1)
        if v>u+.05:k=(x['e']-x['a'])/(o1-o0);r.append((x['a']+(u-o0)*k,x['a']+(v-o0)*k))
    return r
def load(f,s,d):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i','/home/claude/vk/music/'+f+'.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    if len(x)<d*SR-SR:print('SHORT',f,len(x)/SR,d)
    e=np.sqrt((x**2).mean());return x*(.1/e)
bed=np.zeros((N,2))
def put(f,src,t0,t1,g=0,fi=1.2,fo=1.6):
    x=load(f,src,t1-t0);n=len(x);e=np.ones(n);a,b=int(fi*SR),int(fo*SR);e[:a]=np.linspace(0,1,a)**1.4;e[-b:]*=np.linspace(1,0,b)**1.4;i=int(t0*SR);n=min(n,N-i);bed[i:i+n]+=(x*e[:,None]*10**(g/20))[:n]
roadlight=mp(53.29)[0];impact=mp(91.635+.0)[-1]
put('private-reflection',.6,0,A[3]+.3,1,.02,1.4)
put('temple-of-the-manes',8,A[3]-.6,A[9]+2.4,0,1.0,1.2)
put('serpentine-trek',50,A[9]+1.8,A[12]-.1,0,.8,1.2)
put('shores-of-avalon',146,A[12]-.6,A[13]+.3,1,.9,1.6)
put('dark-times',20,A[13]-.8,A[14]+.6,0,1.0,1.2)
put('achilles',.1,roadlight-26.0,A[16]+.0,1,.3,.9)
put('anglozulu',0,A[16]-.35,A[20]-.2,0,.1,1.0)
put('vulcan',12,A[20]-.7,A[21]-.0,0,.7,.6)
put('undaunted',18,A[21]-.25,A[23]-.1,0,.1,.8)
put('ambush',26-(impact-(A[23]-.6)),A[23]-.6,impact+.7,3,.8,.5)
put('clenched-teeth',48,impact-.1,A[25]-.35,1,.02,.15)
put('mourning-song',6,A[25]+.7,A[28]+.2,0,1.5,1.2)
put('mighty-and-meek',8,A[28]-.4,A[31]+.1,1,.5,.9)
put('movement-proposition',30,A[31]-.35,A[33]+.2,-1,.3,1.6)
put('interloper',34,A[33]-.5,A[36]+.1,0,1.2,1.4)
put('eastern-thought',70,A[36]-.7,A[38]+.1,0,.8,1.2)
drop=c('drop')
put('scissors',62,A[38]-.5,drop+1.35,1,.8,.06)                    # cut when the sails fall
put('the-descent',76,drop+2.6,A[44]+.4,2,.5,2.2)
put('failing-defense',52,A[45]-.4,A[48]+.3,1,.3,.8)
put('long-note-three',152,A[48]+1.6,A[49]+.1,-1,1.0,1.0)
put('truth-of-the-legend',4,A[49]-.35,A[52]+.0,1,.05,1.0)
put('tempting-secrets',16,A[52]-.7,A[53]+.6,-1,.8,1.4)
put('atlantean-twilight',96,A[53]-.6,A[55]+.2,1,1.0,2.0)
put('finding-the-balance',4,A[55]+3.6,A[59]+.4,-3,1.2,1.8)
put('arcadia',47.5,A[59]-.8,A[63]+.1,2,1.0,1.4)
put('noble-race',120,A[63]-.6,D,2,.6,3.0)
# under water the world goes dull
uw=np.zeros(N)
for i in('t_dive','t_floor','deep2','dive1','dive2','dive3','chain2'):uw[int(c(i)*SR):int(ce(i)*SR)]=1
uw[int((c('deep1')+.95)*SR):int(ce('deep1')*SR)]=1;k=int(.12*SR);uw=np.convolve(uw,np.ones(k)/k,'same')[:,None]
low=sosfilt(butter(2,620,'lowpass',fs=SR,output='sos'),bed,axis=0)*1.5;bed=bed*(1-uw)+low*uw
sf.write('/home/claude/vk/bed3.wav',bed,SR)
def f(x,k,lo,hi=None):return sosfilt(butter(2,[lo,hi] if hi else lo,k,fs=SR,output='sos'),x)
tt=np.arange(N)/SR;W=rng.standard_normal(N);R=lambda:rng.standard_normal(N)
def env(ss,fade=.35):
    e=np.zeros(N)
    for a,b,g in ss:
        i,j=max(0,int(a*SR)),min(N,int(b*SR));n=j-i
        if n<200:continue
        k=min(int(fade*SR),n//2);q=np.ones(n);q[:k]=np.linspace(0,1,k);q[-k:]=np.linspace(1,0,k);e[i:j]=np.maximum(e[i:j],q*g)
    return e
def grains(ts,lo,hi,tau,g):
    x=np.zeros(N)
    for a,b,k in ts:
        for _ in range(int(round((b-a)*k))):
            i=int(rng.uniform(a,b)*SR);m=int(min(.5,tau*6)*SR)
            if 0<i and i+m<N:x[i:i+m]+=f(rng.standard_normal(m),'bandpass',lo*rng.uniform(.8,1.25),hi)*np.exp(-np.arange(m)/SR/rng.uniform(tau*.5,tau))*rng.uniform(.25,1)
    return x*g
C=[0,6.648,10.768,16.587,22.037,27.507,33.448,36.468,39.0,43.2,50.79,53.29,56.061,62.065,65.365,68.411,71.417,73.367,74.852,80.302,84.402,88.502,91.635,94.485,97.803,102.45,105.8,108.685,112.454,116.535,123.218,128.313,131.513,135.968,139.026,142.627,150.243,155.406,162.267,166.371,170.371,175.399,181.5]
O=lambda i,j,g:[(a,b,g) for a,b in mpi(C[i],C[j])];OT=lambda a,b,g:[(x,y,g) for x,y in mpi(a,b)];Q=lambda i,g,d0=0,d1=0:[(c(i)+d0,ce(i)-d1,g)]
swell=.45+.55*np.abs(np.sin(tt*.62)*np.sin(tt*.41+1));sea=f(W,'bandpass',110,1500)*swell;wind=f(R(),'bandpass',140,620)*(.5+.5*np.sin(tt*.7)*np.sin(tt*.31))
Lr=np.zeros(N)
seaq=O(2,5,.7)+O(8,13,.55)+O(15,16,.5)+O(17,18,.6)+O(20,23,.6)+O(24,28,.7)+O(28,33,.75)+O(35,37,.6)+O(37,39,.75)
for i in 'harbour ask look warships dream1 dream2 general general2 sails1 sails2 sails3 noon1 posts shallow flag rams1 rams2 heave tow1 tow2 drift1 drift2 chain1 silent race cutoff closed back bridge admet boom open'.split():seaq+=Q(i,.6)
seaq+=Q('swell',1.3)+Q('shout',.8)+Q('sinkship',.9)+Q('calm',.28)+Q('egypt',.5)+Q('gift1',.3)+Q('gift2',.3)+[(c('deep1'),c('deep1')+.95,.8)]
Lr+=sea*env(seaq);Lr+=f(W,'bandpass',70,900)*env(O(23,24,2.6)+O(24,25,.8))
Lr+=wind*env(O(4,5,1.2)+O(13,14,.7)+O(27,28,1.3)+O(36,38,1.0)+OT(88.2,91.7,1.8)+Q('kingwall',.8)+Q('anger',.9)+Q('egypt',.7)+Q('noon2',.6)+Q('hill1',1.1)+Q('hill2',1.1)+Q('oldtemple',.8)+Q('swell',.8)+Q('range',.8))
Lr+=f(R(),'bandpass',900,5200)*env(O(23,24,.55)+O(25,27,.42))
Lr+=f(R(),'lowpass',150)*env(O(0,1,1.6)+O(39,42,1.5)+O(18,19,2.2)+Q('rig',2.0)+Q('cut1',1.6))
Lr+=f(R(),'lowpass',240)*(.6+.4*np.sin(tt*1.1))*env([(c(i)+(.95 if i=='deep1' else 0),ce(i),2.2) for i in('t_dive','t_floor','deep1','deep2','dive1','dive2','dive3','chain2')],.12)   # the weight of the sea
# bubbles
bb=np.zeros(N)
for i,kk in(('t_dive',16),('deep1',18),('deep2',26),('dive1',16),('dive2',20),('dive3',22),('chain2',18),('t_floor',3)):
    a,b=S_[i];a+=.95 if i=='deep1' else 0
    for _ in range(int((b-a)*kk)):
        j=int(rng.uniform(a,b)*SR);m=int(rng.uniform(.03,.11)*SR);f0=rng.uniform(260,900)
        if j+m<N:tq=np.arange(m)/SR;bb[j:j+m]+=np.sin(2*np.pi*(f0*tq+f0*2.2*tq**2))*np.hanning(m)*rng.uniform(.15,1)
Lr+=bb*.55
step=np.zeros(N)
def march(a,b,rate,g):
    t=a
    while t<b:
        for _ in range(9):
            i=int((t+rng.normal(0,.018))*SR);m=int(.14*SR)
            if 0<i<N-m:step[i:i+m]+=f(rng.standard_normal(m),'bandpass',80,650)*np.exp(-np.arange(m)/SR/.035)*g*rng.uniform(.4,1)
        t+=rate
for i,j,r,g in((5,6,.581,1.0),(18,19,.463,.8),(34,35,.34,1.2)):
    for a,b in mpi(C[i],C[j]):march(a,b,r/((C[j]-C[i])/(b-a)) if 0 else r,g)
march(c('egypt'),ce('egypt'),.581,.8);march(c('runshore'),ce('runshore'),.33,1.0);march(c('back'),ce('back'),.35,.7);march(c('admet'),ce('admet'),.35,1.1);march(c('gift1'),ce('gift1'),.56,.4);march(c('offer1'),ce('offer1')-.3,.7,.6);march(c('open'),ce('open'),.55,.5);Lr+=step*1.1
g3=lambda L_,k:[(a,b,k) for a,b,_ in L_]
Lr+=grains(g3(O(14,15,1),14)+g3(O(12,13,1),8)+g3(Q('posts',1),6)+g3(Q('shallow',1),8)+g3(Q('trunk',1),10)+g3(Q('hill1',1),10)+g3(Q('hill2',1),8),120,700,.05,1.6)
Lr+=grains(g3(O(12,13,1),3.5)+g3(O(15,16,1),4)+g3(O(31,32,1),2.5)+g3(Q('shallow',1),3)+g3(Q('heave',1),1.4)+g3(Q('deep1',1),3),180,1600,.16,1.6)
Lr+=grains(g3(Q('deep2',1),5)+g3(Q('bridgecut',1),6),50,300,.12,2.0)
Lr+=grains(OT(56.7,60.3,16),70,420,.12,.7)
Lr+=grains(OT(72.7,74.2,34)+OT(80.3,83.3,20)+g3(Q('back',1),16)+g3(Q('bridge',1),12),1100,3600,.07,.65)
Lr+=grains(OT(73.8,74.9,16)+OT(81.3,84.4,12)+g3(Q('back',1),9),260,1500,.03,1.4)
Lr+=grains(OT(89.2,92.2,30)+OT(92.2,95.2,80)+g3(O(34,35,1),30)+g3(O(35,36,1),34)+g3(Q('seer',1),24)+g3(Q('refuge',1),14)+g3(Q('king',1),12)+g3(Q('offer1',1),16)+g3(Q('offer2',1),22)+g3(Q('statue',1),12)+g3(Q('sand1',1),20),700,2900,.018,1.3)
Lr+=f(R(),'bandpass',60,480)*env(OT(92.1,94.8,2.2)+OT(89.4,92.2,.9)+O(35,36,.7)+Q('seer',.35)+Q('offer2',.3))
Lr+=f(R(),'bandpass',1500,6000)*(.7+.3*np.sin(tt*9))*env([(c('sand1')+2.8,ce('sand1'),.45),(c('sand2'),ce('sand2'),.75),(c('sand3'),ce('sand3'),.5)],.5)+f(R(),'bandpass',90,420)*env([(c('sand1')+2.8,ce('sand1'),1.0),(c('sand2'),ce('sand3'),1.4)],.5)   # hot sand
wf=[mp(137.07)[0]]+[x for x in mp(137.07)[1:]]
Lr+=grains([(w,w+2.2/1.0,46) for w in wf],60,520,.14,3.0)
oars=[]
for i,k in(('warships',2),('flag',2.4),('rams1',3),('rams2',2),('silent',4),('race',5),('cutoff',4),('boom',4),('harbour',1.2),('shout',3)):oars+=g3(Q(i,1),k)
Lr+=grains(oars+g3(O(20,21,1),3)+g3(O(19,20,1),2)+g3(O(29,30,1),3)+g3(O(32,33,1),4)+g3(Q('trunk',1),3)+g3(Q('tow1',1),3)+g3(Q('hill1',1),3)+g3(Q('hill2',1),2)+g3(Q('sinkship',1),4),150,480,.10,1.8)
# hammers on the posts, in time with the picture
for i in range(5):
    for s in(0,.5):
        for n_ in range(300,600):
            t=((n_+.47)-i*.37-s)/.9
            if c('posts')<t<ce('posts'):
                j=int(t*SR);m=int(.2*SR);q=np.arange(m)/SR;Lr[j:j+m]+=(f(rng.standard_normal(m),'bandpass',180,1400)*np.exp(-q/.03)*1.1+np.sin(2*np.pi*150*q)*np.exp(-q/.05)*.9)*(.6 if s else 1)
# crowd shout: many voices as filtered noise formants
def crowd(a,b,g):
    n=int((b-a)*SR);x=np.zeros(n);q=np.arange(n)/SR
    for _ in range(26):
        f0=rng.uniform(105,210);p=np.cumsum(f0*(1+.10*np.sin(2*np.pi*rng.uniform(.4,1.2)*q+rng.uniform(0,6))+.12*np.exp(-q/.4))/SR);s=2*(p%1)-1;e=np.clip((q-rng.uniform(0,.25))/.12,0,1)*np.clip((b-a-q)/.7,0,1);x+=s*e*rng.uniform(.4,1)
    y=sum(f(x,'bandpass',lo,hi)*k for lo,hi,k in((500,900,1),(950,1500,.8),(2300,3000,.25)));y=y/np.abs(y).max();i=int(a*SR);Lr[i:i+n]+=y*g
crowd(c('shout')+.35,c('shout')+2.7,1.5);crowd(mpi(139.1,142.5)[0][0],mpi(139.1,142.5)[0][0]+3.2,1.2);crowd(c('admet')+.1,c('admet')+2.6,.7);crowd(c('sand2'),c('sand2')+2.2,.9);crowd(c('boom')+.9,c('boom')+3.4,.9)
Lr=Lr/np.percentile(np.abs(Lr),99.95);Lr=np.clip(Lr,-1,1);sf.write('/home/claude/vk/amb3.wav',np.stack([Lr,np.roll(Lr,467)],1),SR)
v,sr=sf.read(V+'vo.wav');sf.write('/home/claude/vk/voice3.wav',np.interp(tt,np.arange(len(v))/sr,v,right=0),SR)
old=json.load(open('/home/claude/vk/mix2.json'))['sfx'];S=[]
for q in old:
    t=mp(q['t'])
    if t:S.append((t[-1] if q['id'] not in('time-clock',) else t[0],q['id'],q['gain']))
have={q[1] for q in S}
new=[(.12,'bass-rumble-short',2),(c('t_dive')+.02,'transform-empty',0),(c('t_floor')+.05,'bass-sub-drop-short',-4),(c('harbour')+.1,'whoosh-slow-hard',-9),(c('ask')+.1,'foley-fabric-touch',4),(c('temple')+.1,'sting-warm-long',-10),(c('statue')+.1,'shimmer-medium-soft',-8),
(c('kingwall')+.05,'props-book-close',0),(c('oldtemple')+.1,'impact-medium-firm',-8),(c('anger')+.1,'impact-light-firm',-2),(c('egypt')+.1,'cinematic-metal-massive',-12),(c('warships')+.1,'transform-stretch',0),(c('dream1')+.1,'reverse-whoosh-medium-soft',-2),(c('dream1')+.3,'sting-airy-short',-7),(c('dream2')+1,'shimmer-long-bright',-14),
(c('seer')+.05,'appear-dissolve',0),(c('trunk')+.2,'mechanical-ratchet-heavy',-2),(c('deep1')+.98,'transform-fill',4),(c('range')+.1,'riser-1s-strong',-6),(c('flag')+.1,'foley-paper-slide',4),(c('rams1')+.05,'cinematic-drum-big',-4),(c('rams2')+1.1,'impact-heavy-firm',-1),(c('rams2')+1.25,'props-box-open',0),
(c('heave')+.05,'impact-medium-hard',-8),(c('tow1')+.4,'mechanical-ratchet-light',2),(c('tow2')+.8,'transform-grow',0),(c('drift1')+.1,'faller-4s-soft',-6),(c('drift2')+.8,'swish-soft',0),(c('dive1')+.05,'bass-rumble-medium',5),(c('dive2')+.5,'writing-pencil-draw',2),(c('dive3')+.75,'mechanical-latch-light',4),(c('dive3')+.8,'transform-deflate',0),
(c('chain1')+.1,'money-coins-pour',-8),(c('chain1')+.75,'pop-large-bubble',4),(c('chain2')+.6,'mechanical-lock-heavy',0),(c('gift1')+.1,'shimmer-short-soft',-6),(c('gift2')+.4,'money-coin-stack',-8),(c('general2')+.1,'impact-deep-hard',-9),(c('sails1')+2.6,'foley-card-slide',6),(c('sails1')+3.6,'swipe-slow-soft',2),
(c('sails2')+.05,'time-stopwatch',-14),(c('sails3')+1.7,'whoosh-slow-medium',-3),(c('noon1')+.1,'faller-2s-soft',-9),(c('drop')+1.45,'cinematic-slam-massive',0),(c('drop')+1.15,'reverse-whoosh-short-strong',-2),(c('drop')+3.0,'cinematic-drum-massive',-3),(c('silent')+.05,'bass-808-medium',-2),
(c('shout')+1.78,'cinematic-slam-big',2),(c('shout')+1.85,'digital-breach',-14),(c('sinkship')+.6,'transform-shrink',0),(c('runshore')+.1,'whoosh-fast-soft',0),(c('race')+.2,'whoosh-medium-soft',2),(c('cutoff')+1.38,'impact-heavy-hard',2),(c('cutoff')+1.4,'appear-burst',-3),(c('closed')+.1,'boom-drop-soft',-3),
(c('sand1')+2.75,'swipe-slow-firm',0),(c('sand2')+.05,'boom-hit-medium',-2),(c('back')+.1,'boom-drop-medium',-4),(c('calm')+.1,'time-clock-fast',-20),(c('bridge')+1.95,'impact-heavy-soft',2),(c('bridge')+1.98,'foley-wood-touch',8),(c('spear')+.75,'impact-medium-soft',2),(c('spear')+.62,'swish-hard',-4),
(c('boom')+1.28,'cinematic-metal-big',-2),(c('boom')+1.3,'props-splash',5),(c('open')+.1,'boom-hit-strong',-6),(c('refuge')+.1,'bass-sub-drop-medium',-4),(c('king')+.1,'impact-deep-firm',-7),(c('offer1')+.1,'sting-minimal-long',-10),(c('offer2')+.3,'appear-materialise',-6),(c('rig')+.1,'mechanical-switch-heavy',-2),(c('cut1')+.05,'digital-scan-subtle',-6),(c('cut1')+2.2,'mechanical-lock-light',2),
(c('swell')+.1,'whoosh-slow-soft',0),(c('bank')+.7,'data-bar-grow',-12),(c('bridgecut')+.3,'riser-4s-soft',-8),(c('bridgecut')+5.6,'boom-hit-soft',0),(c('hill1')+.05,'cinematic-thunder-big',-10),(c('hill2')+.05,'sting-bold-short',-10),(D-5.2,'boom-drop-strong',-3)]
use={};out=[]
for q in new+S:
    if q[1] in use:continue
    use[q[1]]=1;out.append(q)
Lb={s['id'] for s in json.load(open('/root/ve_kit/node_modules/@fastmotion/sfx/sounds.json'))['sounds']}
for q in out:
    if q[1] not in Lb:print('missing',q)
out=sorted(q for q in out if q[1] in Lb)
json.dump(dict(duration=round(D,2),voice=dict(file='/home/claude/vk/voice3.wav'),music=dict(file='/home/claude/vk/bed3.wav',under=-19,open=-6,swell=[[a,b] for a,b in[(roadlight-.1,roadlight+.9),(impact-.1,impact+.1),(B[2]+.2,A[3]-.1),(B[12]+.1,A[13]-.1),(B[24]+.1,A[25]-.2),(B[28]+.1,A[29]-.1),(B[30]+.1,A[31]-.1),(B[35]+.1,A[36]-.2),(B[42]+.1,A[43]-.1),(B[43]+.1,A[44]-.1),(B[47]+.1,A[48]-.1),(B[50]+.1,A[51]-.1),(B[54]+.1,A[55]-.2),(B[63]+.2,D-.5)]],hush=[[wf[0]-.35,wf[0]-.03],[drop+.9,drop+1.38],[A[25]-.3,A[25]+.1]]),sfx=[dict(t=round(max(.02,t),2),id=i,gain=g,why='') for t,i,g in out],whooshes=30,lufs=-14),open('/home/claude/vk/mix3.json','w'))
print(len(out),'effects',D)
