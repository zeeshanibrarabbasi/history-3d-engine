"""Open silent beats between lines, for picture and sound, without recording again."""
import json,numpy as np,soundfile as sf
D='videos/03-tyre-full/';T=json.load(open(D+'timing_raw.json'));x,sr=sf.read(D+'vo_raw.wav')
GAP={2:1.4,9:.2,12:2.0,20:.8,23:2.0,24:2.8,28:2.6,30:1.2,34:.6,35:1.6,41:2.6,42:3.2,43:1.6,46:1.4,47:2.4,48:1.8,49:.6,50:.9,51:.8,52:1.4,54:2.6,62:1.0}
o=[];add=0;pos=0
for i,c in enumerate(T):
    e=int((c['b']+.02)*sr) if i+1<len(T) else len(x)
    o.append(x[pos:e]);pos=e;c['a']=round(c['a']+add,3);c['b']=round(c['b']+add,3)
    g=GAP.get(i,0);o.append(np.zeros(int(g*sr)));add+=g
sf.write(D+'vo.wav',np.concatenate(o),sr);json.dump(T,open(D+'timing.json','w'),indent=0,ensure_ascii=False);print(T[-1]['b'])
