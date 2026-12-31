import json,re,subprocess
s=open('/tmp/film.js').read();s=s[s.index('const SHOTS=['):s.index('SHOTS.forEach')]
A=[x['a'] for x in json.load(open('/home/claude/history-3d-engine/videos/02-tyre/timing.json'))];B=[x['b'] for x in json.load(open('/home/claude/history-3d-engine/videos/02-tyre/timing.json'))]
C=[eval(m) for m in re.findall(r"^ \[(.*?),\[",s,re.M)]
json.dump([round(c,3) for c in C],open('/home/claude/history-3d-engine/videos/02-tyre/cuts.json','w'));print(len(C))
