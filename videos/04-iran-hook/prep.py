"""Ground patches of the map film: day colour, city lights, height, normals. tex/*.jpg|png|bin + tex/patches.json"""
import re,json,math,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ni
from tiles import grab,ll
os.makedirs('tex',exist_ok=True);os.makedirs('data/c',exist_ok=True)
M={}
for m in re.finditer(r'rgb="(\d+),(\d+),(\d+)"[^>]*sourceValue="\[(-?\d+),(-?\d+)\)',open('srtm.xml').read()):
    r,g,b,lo,hi=map(int,m.groups())
    if lo>-9000:M[(r<<16)|(g<<8)|b]=(lo+hi)/2
LK=np.zeros(1<<24,np.float32)
for k,v in M.items():LK[k]=v
def cg(name,*a):
    f=f'data/c/{name}.png'
    if os.path.exists(f):return Image.open(f)
    im=grab(*a);im.save(f);return im
WELD='Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual';BU='Landsat_Human_Built-up_And_Settlement_Extent'
def height(n,z,b):
    a=np.array(cg('h'+n,'SRTM_Color_Index',12,z,*b,'png',None,'RGBA')).astype(np.int64);H=LK[(a[...,0]<<16)|(a[...,1]<<8)|a[...,2]];H[a[...,3]<10]=0
    return H
def rect(lon0,lon1,lat0,lat1,z):
    x0,y1=ll(lon0,lat0,z);x1,y0=ll(lon1,lat1,z);return int(x0),int(math.ceil(x1)),int(y0),int(math.ceil(y1))
P=[('R',7,rect(28,72,17,46,7)),('T',10,rect(50.4,52.4,34.9,36.4,10)),('I',10,rect(50.3,53.1,32.1,34.3,10)),('S',10,rect(58.7,60.6,35.6,36.9,10)),('N',12,(2629,2644,1633,1648))]
D={};out={}
def up(src,ps,pd,shape):
    """sample parent array src (patch ps) on the pixel grid of patch pd"""
    z0,(ax,_,ay,_2)=ps;z1,(bx,_,by,_2)=pd;k=2.0**(z0-z1);h,w=shape
    X=((bx+(np.arange(w)+.5)/256)*k-ax)*256-.5;Y=((by+(np.arange(h)+.5)/256)*k-ay)*256-.5
    g=np.meshgrid(Y,X,indexing='ij')
    return np.stack([ni.map_coordinates(src[...,c],g,order=1,mode='nearest') for c in range(src.shape[2])],-1) if src.ndim==3 else ni.map_coordinates(src,g,order=1,mode='nearest')
for n,z,b in P:
    day=np.array(cg('d'+n,*(('BlueMarble_ShadedRelief_Bathymetry',8,z,*b,'jpeg') if n=='R' else ('HLS_S30_Nadir_BRDF_Adjusted_Reflectance',12,z,*b,'png','2026-09-13') if n=='N' else (WELD,12,z,*b,'jpeg','2000-12-01')))).astype(np.float32)/255
    H=height(n,z,b);a_,b_=(1.2,4) if n=='R' else (1.8,12) if n=='N' else (1.6,8);h1=ni.gaussian_filter(H,a_);h2=ni.gaussian_filter(H,b_);rg=ni.gaussian_filter(np.abs(h1-h2),b_);q_=np.clip((rg-(2.5 if n=='N' else 5))/(8 if n=='N' else 22),0,1);H=h2*(1-q_)+h1*q_
    lz=min(z,8);k=2**(z-lz);bb=(b[0]//k,-(-b[1]//k),b[2]//k,-(-b[3]//k))
    L=np.array(cg('l'+n,'VIIRS_Black_Marble',8,lz,*bb,'png','2016-01-01')).astype(np.float32)/255;L=np.clip(L.max(-1)-.10,0,1)*1.1 if 0 else np.clip((L[...,0]*.6+L[...,1]*.4)-.16,0,1)*1.19
    L=up(L,(lz,bb),(z,b),H.shape) if k>1 else L
    if n!='R':
        bu=np.array(cg('b'+n,BU,12,z,*b,'png',None,'RGBA')).astype(np.float32);bu=((bu[...,3]>10)&(bu[...,0]>200)&(bu[...,2]<30))*1.;bu=ni.gaussian_filter(bu,.6);print(n,'built',bu.mean())
        rng=np.random.default_rng(5);s=rng.random(H.shape)**7;s=s+.35*ni.gaussian_filter(rng.random(H.shape)**9,.7)*3
        L=np.clip(L*(.05+1.1*bu*(.22+2.3*s)+.30*s*(L>.25)),0,1)
        pr=('R',)+tuple(x[1:] for x in P if x[0]=='R')[0]
        w=b[1]-b[0];yy,xx=np.mgrid[0:H.shape[0],0:H.shape[1]];e=np.minimum.reduce([xx,yy,H.shape[1]-1-xx,H.shape[0]-1-yy])/(H.shape[1]*.16);e=np.clip(e,0,1);e=e*e*(3-2*e)
        par='I' if n=='N' else 'R';pz=[x for x in P if x[0]==par][0]
        pd_,pl_,ph_=D[par];u=lambda a:up(a,pz[1:],(z,b),H.shape)
        dd=u(pd_);
        # colour of the sharper picture is matched to the map under it
        bad=(day.max(-1)<.02);bad=ni.binary_dilation(bad,iterations=3);e=np.minimum(e,np.clip(ni.distance_transform_edt(~bad)/260,0,1)) if n=='N' else e;day[bad]=day[~bad].mean(0)
        m0,s0=day.reshape(-1,3).mean(0),day.reshape(-1,3).std(0);m1=dd.reshape(-1,3).mean(0)
        gain=1.55 if n=='N' else 1.15;day=np.clip((day-m0)*gain+m1*(.55)+m0*.45,0,1)
        day=dd*(1-e[...,None])+day*e[...,None];L=u(pl_)*(1-e)+L*e;H=u(ph_)*(1-e)+H*e
    if n=='N':
        day[...,1]=np.minimum(day[...,1],day[...,0]*.58+day[...,2]*.38)
    D[n]=(day,L,H);h,w=H.shape
    lat=math.atan(math.sinh(math.pi*(1-2*((b[2]+b[3])/2)/2**z)));mpp=40075016/2**z/256*math.cos(lat)
    Hs=H;gy,gx=np.gradient(Hs,mpp);ex={'R':9,'T':3.2,'I':3.2,'S':3.2,'N':1.7}[n];nx,ny=-gx*ex,gy*ex;nl=np.sqrt(nx*nx+ny*ny+1)
    Image.fromarray((np.clip(day,0,1)*255).astype(np.uint8)).save(f'tex/{n}_day.jpg',quality=93)
    Image.fromarray(np.stack([(nx/nl*.5+.5)*255,(ny/nl*.5+.5)*255,np.sqrt(np.clip(L,0,1))*255],-1).clip(0,255).astype(np.uint8)).save(f'tex/{n}_nl.png')
    gw=641 if n=='R' else 641 if n=='N' else 385;gh=int(round((gw-1)*h/w))+1
    yy=np.linspace(0,h-1,gh);xx=np.linspace(0,w-1,gw);Hm=ni.map_coordinates(ni.gaussian_filter(H,max(0,w/gw*.35)),np.meshgrid(yy,xx,indexing='ij'),order=1).astype(np.float32);Hm.tofile(f'tex/{n}_h.bin')
    out[n]=dict(z=z,b=list(b),gw=gw,gh=gh,w=w,h=h,mpp=mpp);print(n,out[n],H.min(),H.max(),flush=True)
json.dump(out,open('tex/patches.json','w'));np.save('data/N_h.npy',D['N'][2]);np.save('data/N_d.npy',D['N'][0])
