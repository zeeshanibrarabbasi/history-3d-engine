"""t_v1 + gaps -> t.json, vo.wav (gaps are whole 2 s chunks, so untouched pictures can be used again)"""
import json,numpy as np,soundfile as sf
J=json.load(open('film/t_v1.json'));v,sr=sf.read('film/vo_v1.wav');ids=[x['id'] for x in J['L']];a0={x['id']:x['a'] for x in J['L']}
off=lambda i:(2 if ids.index(i)>=ids.index('hit') else 0)+(2 if ids.index(i)>=ids.index('m1') else 0)
c1=int((a0['hit']-.3)*sr);c2=int((a0['m1']-.3)*sr);z=np.zeros(2*sr);v=np.concatenate([v[:c1],z,v[c1:c2],z,v[c2:]]);D=340.02;v=np.concatenate([v,np.zeros(max(0,int(D*sr)-len(v)))])
for x in J['L']:o=off(x['id']);x['a']=round(x['a']+o,3);x['b']=round(x['b']+o,3)
J['D']=D;sf.write('film/vo.wav',v,sr);json.dump(J,open('film/t.json','w'))
