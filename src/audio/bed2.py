import json,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
SR=48000;V='/home/claude/history-3d-engine/videos/02-tyre/';T=json.load(open(V+'timing.json'));A=[x['a'] for x in T];B=[x['b'] for x in T];D=B[-1]+2.4;N=int(D*SR);rng=np.random.default_rng(5)
def load(f,s,d):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i','/home/claude/vk/music/'+f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    e=np.sqrt((x**2).mean());return x*(.1/e)
bed=np.zeros((N,2))
def put(f,src,t0,t1,g=0,fi=1.2,fo=1.6):
    x=load(f,src,t1-t0);n=len(x);e=np.ones(n);a,b=int(fi*SR),int(fo*SR);e[:a]=np.linspace(0,1,a)**1.4;e[-b:]*=np.linspace(1,0,b)**1.4;i=int(t0*SR);n=min(n,N-i);bed[i:i+n]+=(x*e[:,None]*10**(g/20))[:n]

put('private-reflection.mp3',.6,0,27.9,1,.02,1.2)
put('achilles.mp3',.1,A[7]+2.05-26.0,A[8]-.05,1,.3,.9)              # its big entry lands when the road of light appears
put('anglozulu.mp3',0,A[8]-.35,A[11]+.2,0,.1,.7)                    # work
put('undaunted.mp3',18,A[11]-.15,A[13]-.1,0,.1,.8)                  # arrows, towers
put('ambush.mp3',26-(A[14]-(A[13]-.6)),A[13]-.6,A[14]+.7,3,.8,.5)   # climbs to the impact
put('clenched-teeth.mp3',48,A[14]-.1,B[14]+.15,1,.02,.12)           # fire and storm, cut dead
put('mourning-song.mp3',6,A[15]+.6,A[18]+.2,0,1.5,1.2)
put('mighty-and-meek.mp3',8,A[18]-.4,A[21]+.1,1,.5,.6)              # the fleet
put('truth-of-the-legend.mp3',4,A[21]-.3,A[24]-.0,0,.05,.8)         # the last attack
put('tempting-secrets.mp3',16,A[24]-.7,A[26]+.3,-1,.8,1.4)
put('arcadia.mp3',47.5,A[26]-.8,D,2,1.0,2.6)
sf.write('/home/claude/vk/bed2.wav',bed,SR)
def f(x,k,lo,hi=None):return sosfilt(butter(2,[lo,hi] if hi else lo,k,fs=SR,output='sos'),x)
tt=np.arange(N)/SR;W=rng.standard_normal(N)
def env(ss,fade=.35):
    e=np.zeros(N)
    for a,b,g in ss:
        i,j=max(0,int(a*SR)),min(N,int(b*SR));n=j-i;k=min(int(fade*SR),n//2);q=np.ones(n);q[:k]=np.linspace(0,1,k);q[-k:]=np.linspace(1,0,k);e[i:j]=np.maximum(e[i:j],q*g)
    return e
def grains(ts,lo,hi,tau,g):
    x=np.zeros(N)
    for a,b,k in ts:
        for _ in range(int((b-a)*k)):
            i=int(rng.uniform(a,b)*SR);m=int(min(.5,tau*6)*SR)
            if i+m<N:x[i:i+m]+=f(rng.standard_normal(m),'bandpass',lo*rng.uniform(.8,1.25),hi)*np.exp(-np.arange(m)/SR/rng.uniform(tau*.5,tau))*rng.uniform(.25,1)
    return x*g
C=json.load(open(V+'cuts.json'));c=lambda i:C[i]
swell=.45+.55*np.abs(np.sin(tt*.62)*np.sin(tt*.41+1));sea=f(W,'bandpass',110,1500)*swell
wind=f(rng.standard_normal(N),'bandpass',140,620)*(.5+.5*np.sin(tt*.7)*np.sin(tt*.31))
L_=np.zeros(N)
L_+=sea*env([(c(1)+2.4,c(5),.75),(c(8),c(13),.55),(c(15),c(16),.5),(c(17),c(18),.6),(c(20),c(23),.6),(c(24),c(28),.7),(c(28),c(33),.75),(c(35),c(37),.6),(c(37),c(39),.75)])
L_+=f(W,'bandpass',70,900)*env([(c(23),B[14]+.2,2.6),(c(24),c(25),.8)])
L_+=wind*env([(c(4),c(5),1.2),(c(13),c(14),.7),(c(27),c(28),1.3),(c(36),c(38),1.0),(A[13]+3.4,A[14],1.8)])
L_+=f(rng.standard_normal(N),'bandpass',900,5200)*env([(c(23),B[14]+.15,.55),(c(25),c(27),.42)])          # rain
L_+=f(rng.standard_normal(N),'lowpass',150)*env([(0,c(1)+1.6,1.6),(c(39)+1.5,c(41),1.5),(c(18),c(19),2.2)]) # traffic, wheels of the towers
step=np.zeros(N)                                                       # marching: feet in time
def march(a,b,rate,g):
    global step
    t=a
    while t<b:
        for _ in range(9):
            i=int((t+rng.normal(0,.018))*SR);m=int(.14*SR)
            if 0<i<N-m:step[i:i+m]+=f(rng.standard_normal(m),'bandpass',80,650)*np.exp(-np.arange(m)/SR/.035)*g*rng.uniform(.4,1)
        t+=rate
march(c(5),c(6),.581,1.0);march(c(18),c(18)+5,.463,.8);march(c(34),c(35),.34,1.2);L_+=step*1.1
L_+=grains([(c(14),c(15),14),(c(12),c(13),8)],120,700,.05,1.6)         # loads and feet on the road
L_+=grains([(c(12),c(13),3.5),(c(15),c(16),4),(c(31),c(32),2.5)],180,1600,.16,1.6)   # stones into water
L_+=grains([(A[8]+.2,A[8]+3.8,16)],70,420,.12,.7)                      # walls coming down
L_+=grains([(A[11]+1.15,A[11]+2.6,34),(A[12]+5.2,A[12]+8.2,20)],1100,3800,.07,.75)   # arrows passing
L_+=grains([(A[11]+2.2,A[12]-.2,16),(A[12]+6.2,A[13]-.4,12)],260,1500,.03,1.5)       # arrows landing
L_+=grains([(A[13]+4.4,A[14],30),(A[14],A[14]+3.0,80),(c(34),c(35),30),(c(35),c(36),34)],700,2900,.018,1.3)   # fire
L_+=f(rng.standard_normal(N),'bandpass',60,480)*env([(A[14]-.1,A[14]+2.6,2.2),(A[13]+4.6,A[14],.9),(c(35),c(36),.7)])
L_+=grains([(A[22]+.8,A[22]+3.0,46)],60,520,.14,3.0)                    # the wall
L_+=grains([(c(20),c(21),3),(c(19),A[13]-.4,2),(c(29),c(30),3),(c(32),c(33),4)],150,480,.10,1.8)              # timber and oars
L_=L_/np.percentile(np.abs(L_),99.95);L_=np.clip(L_,-1,1);sf.write('/home/claude/vk/amb2.wav',np.stack([L_,np.roll(L_,467)],1),SR)
v,sr=sf.read(V+'vo.wav');sf.write('/home/claude/vk/voice2.wav',np.interp(tt,np.arange(len(v))/sr,v,right=0),SR)
a=lambda i,k=0:round(A[i]+k,2)
S=[(.12,'bass-rumble-short',2),(a(1,.0),'reverse-whoosh-long-soft',-2),(a(1,3.0),'impact-deep-soft',0),(a(2,-.4),'cinematic-drum-big',-3),(a(2,5.0),'time-clock',-9),
(a(3,.3),'boom-hit-soft',0),(a(4,2.7),'impact-heavy-soft',-4),(a(4,4.0),'props-splash',4),(a(5,-.45),'bass-808-long',-3),(a(6,-.35),'impact-light-soft',-2),(a(7,2.05),'sting-airy-long',-4),(a(7,3.6),'bass-sub-drop-medium',-4),
(a(8,.4),'bass-rumble-long',7),(a(8,2.0),'impact-medium-soft',-9),(a(9,3.1),'foley-wood-touch',0),(a(11,1.1),'riser-1s-soft',3),(a(11,1.75),'whoosh-medium-medium',5),(a(12,.1),'foley-wood-slide',14),(a(12,4.0),'mechanical-latch-heavy',0),
(a(13,1.0),'mechanical-switch-heavy',-2),(a(13,3.6),'whoosh-slow-soft',0),(a(13,4.6),'appear-burst',-4),(a(14,-.12),'cinematic-slam-big',1),(a(14,.5),'boom-drop-medium',-2),(a(14,3.0),'cinematic-thunder-big',0),(a(14,4.75),'cinematic-thunder-massive',-2),
(a(16,.45),'bass-rumble-medium',8),(a(17,-.4),'shimmer-long-soft',-6),(a(18,-.5),'sting-bold-long',-7),(a(19,-.1),'foley-fabric-slide',2),(a(20,-.4),'whoosh-slow-medium',-3),(a(21,2.75),'mechanical-slider-heavy',0),
(a(22,.75),'cinematic-metal-big',-5),(a(22,.95),'impact-heavy-hard',1),(a(23,-.5),'cinematic-drum-massive',-3),(a(24,-.3),'bass-sub-drop-long',-4),(a(26,-.4),'faller-2s-soft',-8),(a(28,.0),'appear-materialise',-5),(a(29,.0),'impact-deep-firm',-2),(a(29,2.45),'boom-drop-soft',0)]
Lb={s['id'] for s in json.load(open('/root/ve_kit/node_modules/@fastmotion/sfx/sounds.json'))['sounds']}
for q in S:
    if q[1] not in Lb:print('missing',q)
S=[q for q in S if q[1] in Lb]
json.dump(dict(duration=round(D,2),voice=dict(file='/home/claude/vk/voice2.wav'),music=dict(file='/home/claude/vk/bed2.wav',under=-17.5,open=-6,swell=[[a(7,2.0),a(7,2.9)],[a(14,-.1),a(14,.1)],[a(3,-.8),a(3,-.05)],[a(18,-.7),a(18,-.05)],[a(29,2.6),a(29,4.4)],[B[20]+.1,a(21,-.1)],[B[22]+.05,a(23,-.1)]],hush=[[a(22,.42),a(22,.74)],[B[14]+.12,a(15,.3)]]),sfx=[dict(t=t,id=i,gain=g,why='') for t,i,g in S],lufs=-14),open('/home/claude/vk/mix2.json','w'))
print(len(S),'effects',D)
import sys
