import skia,numpy as np
from PIL import Image,ImageEnhance
N='/home/claude/history-3d-engine/fonts/ArchivoBlack-Regular.ttf';tf=skia.Typeface.MakeFromFile(N)
def go(src,out,T,crop,con,sat,br):
    im=Image.open(src).convert('RGB').crop(crop).resize((1280,720),Image.LANCZOS);im=ImageEnhance.Brightness(im).enhance(br);im=ImageEnhance.Contrast(im).enhance(con);im=ImageEnhance.Color(im).enhance(sat)
    A=np.array(im.convert('RGBA'));s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType);c=s.getCanvas()
    for t,x,y,z,col in T:
        f=skia.Font(tf,z);f.setEdging(skia.Font.Edging.kAntiAlias);b=skia.TextBlob.MakeFromString(t,f);c.drawTextBlob(b,x,y+8,skia.Paint(AntiAlias=True,Color=skia.Color(0,0,0,230),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16)));c.drawTextBlob(b,x,y,skia.Paint(AntiAlias=True,Color=skia.Color(6,8,14),Style=skia.Paint.kStroke_Style,StrokeWidth=18,StrokeJoin=skia.Paint.kRound_Join));c.drawTextBlob(b,x,y,skia.Paint(AntiAlias=True,Color=skia.Color(*col)));print(t,x+f.measureText(t))
    Image.fromarray(A[...,:3]).save(out,quality=93)
go('/tmp/t1.png','Iran-thumbnail-1.jpg',[('TOO',95,215,168,(255,255,255)),('DEEP?',722,215,150,(255,205,60))],(130,35,1790,969),1.18,1.25,1.12)
go('/tmp/t2.png','Iran-thumbnail-2.jpg',[('IRAN',50,205,190,(255,255,255)),('2 AM',700,205,190,(255,205,60))],(160,60,1760,960),1.15,1.2,1.1)
