import numpy as np,soundfile as sf,json,math
from scipy.signal import butter,sosfilt,resample_poly
sr=48000;T=json.load(open('out/t.json'));S=[a for a,b,_ in T];E=[b for a,b,_ in T];D=E[-1]+1.6;N=int(D*sr);rng=np.random.default_rng(3)
v,_=sf.read('out/vo.wav');v=resample_poly(v,2,1);vo=np.zeros(N);vo[:min(N,len(v))]=v[:N];vo*=.85/abs(vo).max()
def f(x,k,lo,hi=None):return sosfilt(butter(2,[lo,hi] if hi else lo,k,fs=sr,output='sos'),x)
def nz(d):return rng.standard_normal(int(d*sr))
mu=np.zeros((N,2));fx=np.zeros((N,2))
def add(b,x,t,g=1,p=0):
    i=int(t*sr);
    if i<0 or i>=N:return
    x=x[:N-i];b[i:i+len(x),0]+=x*g*min(1,1-p);b[i:i+len(x),1]+=x*g*min(1,1+p)
def tm(d):return np.arange(int(d*sr))/sr
def drum(f0=58,d=1.1):
    t=tm(d);return np.sin(2*np.pi*(f0*t+22*(1-np.exp(-t*26))/26*3))*np.exp(-t*4.2)+f(nz(d),'lowpass',420)*np.exp(-t*22)*.5
def pluck(fr,d=2.2):
    n=int(sr/fr);b=f(rng.standard_normal(n),'lowpass',2600);o=np.zeros(int(d*sr))
    for i in range(0,len(o),n):
        k=min(n,len(o)-i);o[i:i+k]=b[:k];b=.994*(.5*b+.5*np.roll(b,1))
    return o/abs(o).max()
def pad(frs,d,a=1.0):
    t=tm(d);x=sum(sum(np.sin(2*np.pi*fr*k*(1+dt)*t+fr)/k**1.8 for k in range(1,6)) for fr in frs for dt in(-.0022,.0019));e=np.minimum(1,t/a)*np.minimum(1,(d-t)/a);return x*e/(len(frs)*4)
# music: D minor pulse builds to the breach, thin and curious after, lifts to major on the reveal
beat=60/96;A=146.83
prog=[[73.4,146.8,174.6,220],[58.3,116.5,174.6,233.1],[65.4,130.8,196,261.6],[73.4,146.8,220,293.7]]
t=0;i=0;end=S[4]+.75
while t<end:
    add(mu,pad(prog[i%4],beat*8+.8,.5),t,.20);i+=1;t+=beat*8
seq=[293.7,220,349.2,293.7,440,349.2,293.7,261.6]
t=0;k=0
while t<end-.1:
    lv=.10+.10*min(1,t/end);add(mu,pluck(seq[k%8]*(1 if k%16<12 else .75)),t,lv,(-.35,.35)[k%2])
    if k%8 in(0,3,6) :add(mu,drum(55),t,.26+.22*(t>S[1]))
    if t>S[2] and k%2:add(mu,f(nz(.09),'bandpass',1800,5200)*np.exp(-tm(.09)*45),t,.10,.3)
    t+=beat/2;k+=1
add(mu,drum(42,2.6),end,.95)
t=S[5]+.1
for c in([146.8,220,293.7],[130.8,196,329.6],[116.5,174.6,293.7]):add(mu,pad(c,3.0,.9),t,.22);t+=2.4
for j,n in enumerate([587.3,440,698.5,587.3,523.3,440,659.3,587.3,466.2,587.3,698.5]):add(mu,pluck(n),S[5]+.3+j*beat,.13,(-.4,.4)[j%2])
add(mu,pad([73.4,146.8,220,293.7,370],D-S[6]+.2,.25),S[6]-.1,.42)
for j,n in enumerate([293.7,370,440,587.3,740]):add(mu,pluck(n,2.4),S[6]+.05+j*.14,.17)
# effects, one per moment
tt=tm(D);sea=f(nz(D),'bandpass',180,1500)[:N]*(.55+.45*np.sin(2*np.pi*tt[:N]/5.3));se=np.interp(tt[:N],[0,S[1],S[2],S[3],S[5],E[5],D],[1,.45,.35,.9,.6,.4,.9]);fx+=(sea*se*.035)[:,None]
x=np.zeros(int(4.6*sr))
for m in range(15):
    q=f(nz(.16),'bandpass',120,900)*np.exp(-tm(.16)*28);i0=int(m*.3*sr);x[i0:i0+len(q)]+=q
add(fx,x*np.linspace(.3,1,len(x)),S[1]+.4,.16)                     # marching
for m in range(16):
    q=f(nz(.5),'bandpass',90,1100)*np.exp(-tm(.5)*rng.uniform(8,15));add(fx,q,S[2]+.15+m*.2,rng.uniform(.12,.24),rng.uniform(-.5,.5)) # rubble
for m in range(15):
    d=.55;q=f(nz(d),'bandpass',500,2600)*np.sin(np.pi*np.minimum(1,tm(d)/d))**2*np.exp(-tm(d)*5);add(fx,q,S[2]+1.9+m*.33,rng.uniform(.12,.2),rng.uniform(-.4,.4)) # splashes
b=S[4]+.75;d=2.6;add(fx,f(nz(d),'lowpass',700)*np.exp(-tm(d)*2.2),b,.42)
for m in range(14):add(fx,f(nz(.3),'bandpass',200,1500)*np.exp(-tm(.3)*16),b+.12+m*.11,.2*(1-m/18),rng.uniform(-.6,.6))
d=E[5]-S[5]-2.6;w=f(nz(d),'bandpass',300,1300)*np.sin(np.pi*tm(d)/d)**1.5;add(fx,w,S[5]+2.5,.10)  # wind of centuries
for m in range(22):
    q=np.sin(2*np.pi*(420+m*17)*tm(.07))*np.exp(-tm(.07)*60);add(fx,q,E[5]-1.2+m*.07,.045,rng.uniform(-.6,.6)) # modern city pops

# --- weather and fire layers for the 3D cut
def layer(x,ks,vs,g):
    global fx
    e=np.interp(tt[:N],ks,vs);fx+=np.stack([x[:N],np.roll(x[:N],311)],1)*(e*g)[:,None]
r=f(nz(D+.1),'bandpass',900,6500)*.8+f(nz(D+.1),'bandpass',250,900)*.5
layer(r,[S[2]+1.6,S[3]-.2,E[3],S[4]+.6,S[4]+1.6],[0,1,1,.45,0],.075)                 # rain bed
dr=np.zeros(N)                                                                      # single close drops
for m in range(150):
    t0=rng.uniform(S[3]-.6,S[4]+.4);q=np.sin(2*np.pi*rng.uniform(1100,2300)*tm(.03))*np.exp(-tm(.03)*170);i0=int(t0*sr);dr[i0:i0+len(q)]+=q*rng.uniform(.2,1)
layer(dr,[0,D],[1,1],.03)
for k,(t0,g,lo) in enumerate([(S[3]+.98,.55,190),(S[3]+2.3,.40,130)]):               # thunder, soft attack so it never stabs
    d=3.4;q=f(nz(d),'lowpass',lo)*(1-np.exp(-tm(d)*22))*np.exp(-tm(d)*1.25)*(1+.5*np.sin(2*np.pi*3.1*tm(d)+k));q/=abs(q).max();add(fx,q,t0,g,(-.35,.35)[k])
cr=np.zeros(N)                                                                      # fire crackle
for m in range(170):
    t0=rng.uniform(S[4]+.3,S[5]+2.4);L=rng.uniform(.006,.03);q=f(nz(.05),'bandpass',700,3200)*np.exp(-tm(.05)/L);i0=int(t0*sr);cr[i0:i0+len(q)]+=q*rng.uniform(.2,1)
layer(cr,[S[4]+.2,S[4]+.9,S[5]+1,S[5]+2.6],[0,1,.7,0],.10)
layer(f(nz(D+.1),'lowpass',240),[S[4]+.2,S[4]+.9,S[5]+1,S[5]+2.6],[0,1,.6,0],.16)
layer(f(nz(D+.1),'bandpass',220,620),[S[5]+1.8,S[5]+3.6,E[5]-.8,S[6]+.4],[0,1,1,0],.10)  # hollow fog air
for m,n in enumerate([1174.7,880,1318.5]):                                           # distant glassy bells in the fog
    q=(np.sin(2*np.pi*n*tm(2.4))+.3*np.sin(2*np.pi*n*2.76*tm(2.4)))*np.exp(-tm(2.4)*2.6)*(1-np.exp(-tm(2.4)*90));add(fx,q,S[5]+3+m*1.15,.035,(-.6,.6,0)[m])
for m in range(6):                                                                  # gulls when the fog lifts
    d=.34;q=np.sin(2*np.pi*np.cumsum(1250+420*np.sin(np.pi*tm(d)/d))/sr)*np.sin(np.pi*tm(d)/d)**2;add(fx,f(q,'lowpass',2600),S[6]+.5+m*.36+(m%2)*.09,.028*(1-m*.1),(-.7,.6)[m%2])
env=np.convolve(abs(vo),np.ones(4800)/4800,'same');duck=1-.55*np.clip(env/.09,0,1);duck=np.convolve(duck,np.ones(6000)/6000,'same')
mu/=abs(mu).max();fd=np.ones(N);n=int(.9*sr);fd[-n:]=np.linspace(1,0,n)
m=(mu*.55*duck[:,None]+fx*.8*(.6+.4*duck[:,None]))*fd[:,None]+vo[:,None]*.95
m=np.tanh(m*.95);sf.write('out/mix3d.wav',m,sr)
