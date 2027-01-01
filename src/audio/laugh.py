import numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import resample
M='/home/claude/yt/models';k=Kokoro(M+'/kokoro.onnx',M+'/voices.bin');SR=48000
def v(t,vo,sp,p=1.):
    a,sr=k.create(t,voice=vo,speed=sp,lang='en-us');nz=np.where(abs(a)>.01)[0];a=a[nz[0]:nz[-1]+800];a=resample(a,int(len(a)*SR/sr/p));return a/abs(a).max()
def mk(n,L,items):
    y=np.zeros((int(L*SR),2))
    for t,txt,vo,sp,p,g,pan in items:
        a=v(txt,vo,sp,p);i=int(t*SR);a=a[:len(y)-i];q=np.ones(len(a));m=min(4800,len(a)//3);q[-m:]=np.linspace(1,0,m);y[i:i+len(a)]+=(a*q*g)[:,None]*np.array([1-pan,pan])*1.4
    for d,g in((.043,.25),(.081,.16),(.127,.1)):
        z=int(d*SR);y[z:]+=y[:-z]*g
    y[-9600:]*=np.linspace(1,0,9600)[:,None];sf.write(f'/home/claude/vk/{n}.wav',y/abs(y).max()*.8,SR);print(n)
H='Ha ha ha ha ha ha!';H2='Hah! Hah hah hah hah!';H3='Heh heh heh heh heh!'
mk('laughA',2.3,[(0,H,'am_onyx',1.25,.94,1,.35),(.15,H2,'bm_lewis',1.2,1.0,.8,.7),(.4,'Hee haw! Hee haw!','am_fenrir',1.1,1.08,1.1,.5),(.6,H3,'am_michael',1.3,1.05,.6,.25),(1.1,H,'bm_daniel',1.3,.97,.7,.65)])
mk('laughB',1.75,[(0,H2,'am_onyx',1.3,.94,.8,.35),(.05,H,'bm_lewis',1.3,1.0,.7,.7),(.70,'Whoa! Aaaaaah!','am_puck',1.15,1.1,1.1,.5)])
mk('laughC',1.7,[(0,H,'am_onyx',1.3,.92,1,.4),(.1,H2,'bm_daniel',1.25,1.05,.9,.65),(.2,H3,'am_fenrir',1.3,1.0,.7,.2),(.35,H,'am_michael',1.35,1.1,.7,.75)])
