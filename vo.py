import json,numpy as np,soundfile as sf,time
from kokoro_onnx import Kokoro
k=Kokoro('models/kokoro.onnx','models/voices.bin')
L=["This city was an island. Half a mile of open sea on every side that mattered.",
"In 332 BC, Alexander the Great arrived with an army, but not enough ships to take it.",
"So he tore down the old city on the shore, and threw it into the sea.",
"Stone by stone, he built a road across the water.",
"Seven months in, the walls came down.",
"But here is the strange part. The road never left. Sand piled up against it, for twenty-three centuries.",
"And today, the island is gone."]
L[0]="This city was an island. Half a mile of open sea between its walls and the shore."
t0=time.time();out=[];t=0.25;T=[];sr=24000;buf=[np.zeros(int(.25*sr))]
gap=[.35,.3,.25,.35,.55,.35,1.6]
for l,g in zip(L,gap):
    a,sr=k.create(l,voice='am_michael',speed=1.04,lang='en-us')
    nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-400):nz[-1]+1200]
    T.append((round(t,2),round(t+len(a)/sr,2),l));buf+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
v=np.concatenate(buf);sf.write('out/vo.wav',v,sr);json.dump(T,open('out/t.json','w'))
for x in T:print(x)
print('total',t,'gen',time.time()-t0)
