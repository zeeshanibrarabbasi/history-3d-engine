import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/yt/models/kokoro.onnx','/home/claude/yt/models/voices.bin')
L=[("Barely a day into the new year, America and Israel hit Iran.",.22),
("Tehran.",.2),("Isfahan.",.2),("And Mashhad, aiming for the supreme leader himself.",.4),
("Bombers flew more than fifteen hours, from America.",.38),
("Then, on an island in the Strait of Hormuz, came the mother of all bombs.",1.55),
("But Trump says one more target is highly likely.",.3),
("This mountain.",.55),
("Its tunnels may lie a hundred metres down.",.3),
("America's best bunker buster reaches about sixty.",.5),
("So what is down there?",.35),
("And why does nobody outside Iran know?",1.6)]
t=.35;T=[];sr=24000;buf=[np.zeros(int(.35*sr))]
for l,g in L:
    a,sr=k.create(l,voice='bm_george',speed=1.06,lang='en-gb')
    nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-300):nz[-1]+1400]
    T.append(dict(a=round(t,3),b=round(t+len(a)/sr,3),s=l));buf+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
v=np.concatenate(buf);sf.write('/home/claude/geo/vo.wav',v,sr);json.dump(T,open('/home/claude/geo/t.json','w'))
for x in T:print(x['a'],x['b'],x['s'])
print('total',t)
