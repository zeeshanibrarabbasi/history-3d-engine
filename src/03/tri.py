"""three pictures in a row around given moments: tri.py t:x:y,... OUT"""
import subprocess,sys
from PIL import Image,ImageDraw
Q=[tuple(map(float,q.split(':'))) for q in sys.argv[1].split(',')];n=-(-len(Q)//2);S=Image.new('RGB',(1920,n*135))
for j,(t,x,y) in enumerate(Q):
    f=round(t*24)
    for c,g in enumerate((f-1,f,f+1)):
        subprocess.run(['ffmpeg','-y','-v','error','-i',f'out/03c/clean_{g//96:03d}.mp4','-vf',f"select='eq(n,{g%96})'",'-frames:v','1','/tmp/fr.png'],check=True)
        a=Image.open('/tmp/fr.png').convert('RGB');X=min(max(int(x*1920)-280,0),1280);Y=min(max(int(y*1080)-90,0),810);S.paste(a.crop((X,Y,X+640,Y+270)).resize((320,135)),((j%2)*960+c*320,(j//2)*135))
    ImageDraw.Draw(S).text(((j%2)*960+4,(j//2)*135+2),str(t),fill='yellow')
S.save(sys.argv[2],quality=92)
