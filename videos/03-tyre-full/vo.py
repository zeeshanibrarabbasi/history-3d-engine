"""Full narration with word-group captions. Run from the repo root with models/ in place."""
import json,re,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
M=sys.argv[1];k=Kokoro(M+'/kokoro.onnx',M+'/voices.bin');D='videos/03-tyre-full/'
FIX={'Tyre':'Tire','Byblos':'Bibbloss','Admetus':'Admeetus'}
sec=0;L=[]
for l in open(D+'SCRIPT.md'):
    if l.startswith('## '):sec=int(l[3])
    if l.startswith('V:'):v,s=l[2:].split(' | S:');L.append((sec,v.strip(),s.strip()))
LONG=('open sea.','told him no.','sea floor.','broke in.','starve it.','lost a battle.','and pray.','pray there.','into the sea.','no fleet.','his back.','into the city.','be terrible.','to an island?','through the sea.','just disappeared.','waiting for.','let it go.','still standing.','own it.','was over.','with sails.','its cage.','the stone.','was doing it.','the ropes.','used chains.','make peace.','were you.','wall of sails.','his tent.','came down.','almost empty.','way home.','fight again.','get it out.','weak place.','calm sea.','the stones.','behind him.','every side.','as slaves.','temple of Heracles.','his offering.','road away.','the layers.','hidden bridge.','any more.','this traffic.','ended it.','next siege.')
buf=[];t=.35;sr=24000;buf.append(np.zeros(int(t*sr)));T=[]
for i,(s,v,scr) in enumerate(L):
    x=v
    for a,b in FIX.items():x=x.replace(a,b)
    a,sr=k.create(x,voice='bm_george',speed=.95,lang='en-gb');nz=np.where(abs(a)>.008)[0];a=a[max(0,nz[0]-300):nz[-1]+1500]
    g=.42+(.55 if v.endswith(LONG) else 0)+(.9 if i+1<len(L) and L[i+1][0]!=s else 0)
    T.append(dict(i=i,sec=s,a=round(t,3),b=round(t+len(a)/sr,3),v=v,s=scr));buf+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
sf.write(D+'vo.wav',np.concatenate(buf),sr);json.dump(T,open(D+'timing.json','w'),indent=0,ensure_ascii=False)
print('lines',len(T),'seconds',round(t,1))
for x in T:print(x['i'],x['sec'],x['a'],x['b'],x['v'][:60])
