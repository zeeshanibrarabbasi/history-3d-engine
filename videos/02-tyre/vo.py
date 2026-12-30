"""Full narration with word-group captions. Run from the repo root with models/ in place."""
import json,re,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
M=sys.argv[1];k=Kokoro(M+'/kokoro.onnx',M+'/voices.bin');D='videos/02-tyre/'
FIX={'Tyre':'Tire','Byblos':'Bibbloss'}
sec=0;L=[]
for l in open(D+'SCRIPT.md'):
    if l.startswith('## '):sec=int(l[3])
    if l.startswith('V:'):v,s=l[2:].split(' | S:');L.append((sec,v.strip(),s.strip()))
LONG=('open sea.','told him no.','broke in.','lost a battle.','into the sea.','no fleet.','to an island?','through the sea.','waiting for.','let it go.','own it.','was over.','its cage.','found it.','as slaves.','road away.','any more.','this traffic.')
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
