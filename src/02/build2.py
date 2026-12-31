import re
L=open('/home/claude/history-3d-engine/gl/scene.js').read().split('\n')
f=lambda s:next(i for i,l in enumerate(L) if l.startswith(s))
head=L[:f('// people')];sg=L[f('// siege towers'):f('// ships')];rub=L[f('// rubble'):f('// ---------- the look over time')]
end=L[f('function reflect()'):]
s='\n'.join(head+[open('/tmp/people.js').read()]+sg+['__SHIPS__']+rub+['__FILM__']+end)
s=s.replace("""const T=await (await fetch('/out/t.json')).json(),S=T.map(a=>a[0]),E=T.map(a=>a[1]),DUR=E[6]+1.6;""","""const T=await (await fetch('timing.json')).json(),A=T.map(a=>a.a),B=T.map(a=>a.b),DUR=B[B.length-1]+2.4;""")
# B is also the box helper in the kit: rename the cue array
s=s.replace("B=T.map(a=>a.b),DUR=B[B.length-1]","Be=T.map(a=>a.b),DUR=Be[Be.length-1]")
film=open('/tmp/film.js').read();film=re.sub(r"\bB\[(\d+)\]",r"Be[\1]",film)
s=s.replace('__FILM__',film)
s=s.replace("hit=mx>0&&Math.abs(my)<40","hit=i>=7&&i<=9")
s=s.replace("smoke=sprites(700,false),glow=sprites(900,true)","smoke=sprites(1500,false),glow=sprites(1700,true)")
s=s.replace("window.draw=t=>{update(t);if(fc++%8==0)","window.draw=t=>{const nw=update(t);if(fc++%8==0||nw)").replace("let fc=0;","let fc=0,lastS=-1;").replace("R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;","lastS=curShot;R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;")
# ships need smoke, mat, inst: after sprites
i=s.index("// ---------- post: volumetric fog");s=s.replace('__SHIPS__','');i=s.index("// ---------- post: volumetric fog");s=s[:i]+open('/tmp/ships.js').read()+s[i:]
open('/home/claude/history-3d-engine/videos/02-tyre/scene.js','w').write(s)
