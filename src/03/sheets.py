"""contact sheets of the draft with shot names: sheets.py FROM TO COLS"""
import sys,json,glob
from PIL import Image,ImageDraw
L=json.load(open('/home/claude/history-3d-engine/videos/03-tyre-full/shots.json'))['L'];a,b,c=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);step=int(sys.argv[4]) if len(sys.argv)>4 else 2
f=[i for i in range(int(a*4),int(b*4),step)];w=1920//c;h=w*9//16;per=c*(1880//h)
for k in range(0,len(f),per):
    q=f[k:k+per];S=Image.new('RGB',(1920,h*(-(-len(q)//c))))
    for i,n in enumerate(q):
        try:im=Image.open(f'/tmp/dr/{n:05d}.jpg').resize((w,h))
        except: continue
        t=n/4+.02;s=[x for x in L if x['a']<=t<x['e']];ImageDraw.Draw(im).text((3,1),f"{t:.1f} {s[0]['id'] if s else ''}",fill='yellow');S.paste(im,(i%c*w,i//c*h))
    S.save(f'/tmp/ds_{k//per}.jpg',quality=85);print(f'/tmp/ds_{k//per}.jpg',q[0]/4,q[-1]/4)
