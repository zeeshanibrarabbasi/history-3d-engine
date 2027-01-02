import math,sys,io,requests,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
S=requests.Session()
def ll(lon,lat,z):
    n=2**z;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def grab(layer,tms,z,x0,x1,y0,y1,ext,date='default',mode='RGB'):
    def g(a):
        x,y=a
        u=f"https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/{layer}/default/"+(f"{date}/" if date else '')+f"GoogleMapsCompatible_Level{tms}/{z}/{y}/{x}.{ext}"
        for k in range(4):
            try:
                r=S.get(u,timeout=40)
                if r.status_code==200:return a,Image.open(io.BytesIO(r.content)).convert(mode)
                if r.status_code in(400,404):return a,None
            except Exception:pass
        return a,None
    im=Image.new(mode,((x1-x0)*256,(y1-y0)*256));miss=0
    with ThreadPoolExecutor(12) as e:
        for (x,y),t in e.map(g,[(x,y) for x in range(x0,x1) for y in range(y0,y1)]):
            if t is None:miss+=1
            else:im.paste(t,((x-x0)*256,(y-y0)*256))
    print(layer,z,im.size,'missing',miss,flush=True);return im
