import json,subprocess,sys
L=json.load(open('/home/claude/history-3d-engine/videos/03-tyre-full/shots.json'))['L']
import math
J=[[i,[k/24 for k in range(math.ceil(x['a']*24-1e-6),math.ceil(x['e']*24-1e-6))]] for i,x in enumerate(L) if x['id']=='old']
js="(()=>{const J=%s;return JSON.stringify(J.map(([i,T])=>[i,T.map(t=>siAt(t))]).map(([i,a])=>{const r=[];a.forEach(x=>{r.length&&r[r.length-1][0]===x?r[r.length-1][1]++:r.push([x,1])});return [i,r]}).filter(x=>x[1].length>1))})()"%json.dumps(J)
print(subprocess.run([sys.executable,'/tmp/dbg2.py',js],capture_output=True,text=True).stdout)
