"""The mountain itself: 8.2 km square, real height and colour, finer gullies and rock worked out from the real slopes."""
import json,numpy as np
from PIL import Image
from scipy import ndimage as ni
H=np.load('data/N_h.npy');Dd=np.load('data/N_d.npy');MP=31.80057;C=(1890,1842);HALF=4096.;N=4096
u=(np.arange(N)+.5)/N*2*HALF-HALF;px=C[0]+u/MP;py=C[1]+u/MP     # +x east, +y south
g=np.meshgrid(py,px,indexing='ij');h=ni.map_coordinates(H,g,order=3,mode='nearest').astype(np.float32);cell=2*HALF/N
h=ni.gaussian_filter(h,6);h0=float(h[N//2,N//2])
d=np.stack([ni.map_coordinates(Dd[...,c],g,order=3,mode='nearest') for c in range(3)],-1).astype(np.float32).clip(0,1)
X,Y=np.meshgrid(u.astype(np.float32),u.astype(np.float32))
def hs(ix,iy,s):
    a=np.sin(ix*127.1+iy*311.7+s*74.7)*43758.5453;return a-np.floor(a)
def gull(gx,gy,f,s):
    """one octave of run-off grooves: waves that run down the slope, blended between cells"""
    px,py=X*f,Y*f;ix,iy=np.floor(px),np.floor(py);fx,fy=px-ix,py-iy;c=np.zeros_like(X);sn=np.zeros_like(X);w=np.full_like(X,1e-6);l=np.sqrt(gx*gx+gy*gy)+1e-6;tx,ty=-gy/l*6.283*.9,gx/l*6.283*.9
    for i in(-1,0,1):
        for j in(-1,0,1):
            ox=i+hs(ix+i,iy+j,s)*.8+.1-fx;oy=j+hs(ix+i,iy+j,s+9)*.8+.1-fy;k=np.exp(-(ox*ox+oy*oy)*2.2);ph=ox*tx+oy*ty;c+=np.cos(ph)*k;sn+=np.sin(ph)*k;w+=k
    return c/w,sn/w
def vn(f,s):
    px,py=X*f,Y*f;ix,iy=np.floor(px),np.floor(py);fx,fy=px-ix,py-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
    return (hs(ix,iy,s)*(1-fx)+hs(ix+1,iy,s)*fx)*(1-fy)+(hs(ix,iy+1,s)*(1-fx)+hs(ix+1,iy+1,s)*fx)*fy
gy,gx=np.gradient(ni.gaussian_filter(h,10),cell);sl=np.sqrt(gx*gx+gy*gy);rk=np.clip((ni.gaussian_filter(sl,14)-.07)/.22,0,1);rk=rk*rk*(3-2*rk);ed=np.clip((HALF-np.maximum(np.abs(X),np.abs(Y)))/700,0,1);ed=ed*ed*(3-2*ed);rk*=ed
e=h.copy();amp=34.;f=1/210.;G=np.zeros_like(h)
for o in range(6):
    c,_=gull(gx,gy,f,o*3+1);q=(np.abs(c)-.35)*amp*rk;e+=q;G+=c*rk*.5**(o*.5);ngy,ngx=np.gradient(q,cell);gx=gx+ngx*.75;gy=gy+ngy*.75;amp*=.47;f*=1.95;print(o,flush=True)
for o,(f,a) in enumerate([(1/46,4.5),(1/19,2.6),(1/8.5,1.5)]):e+=(np.abs(vn(f,o+40)-.5)*2-.5)*a*rk
e+=(vn(1/120,70)-.5)*3+(vn(1/17,71)-.5)*.5
np.save('data/hero_e.npy',e.astype(np.float32))
gy,gx=np.gradient(e,cell);S=np.sqrt(gx*gx+gy*gy);cv=ni.gaussian_filter(e,7)-e;ao=np.clip(1-cv*.07,.35,1.15)*np.clip(1-(ni.gaussian_filter(e,28)-e)*.018,.5,1.1)
lum=d.mean(-1,keepdims=True);c=lum+(d-lum)*.95;c=.97*c.mean((0,1))+(c-c.mean((0,1)))*1.3+np.array([.018,0,-.022]);  # warm rock and gravel
strat=.5+.5*np.sin((e+18*(vn(1/300,5)-.5)+X*.08)/7.5);rock=np.stack([.40+.06*strat,.345+.045*strat,.295+.03*strat],-1)*(.72+.56*vn(1/9,33)[...,None])
k=(np.clip((S-.33)/.4,0,1)*.62)[...,None];c=c*(1-k)+rock*k;c*=(.86+.28*vn(1/4.2,50)*.5+.28*vn(1/33,51)*.5)[...,None];c[...,1]=np.minimum(c[...,1],c[...,0]*.56+c[...,2]*.40);c=np.clip(c*np.array([.95,.93,.92]),0.02,1);c=d*(1-ed[...,None])+c*ed[...,None]
# low sun from the east-south-east: shadows are worked out once, by walking the height map toward the sun
EX=1.7;az=np.radians(-24);el=np.radians(13);sx,sy=np.cos(az),-np.sin(az);st=3.;sh=np.ones((N//2,N//2),np.float32);E2=ni.zoom(e,.5,order=1)*EX;c2=cell*2;yy,xx=np.mgrid[0:N//2,0:N//2].astype(np.float32);mn=np.full_like(E2,9.)
t=c2*1.5
while t<2600:
    v=ni.map_coordinates(E2,[yy+sy*t/c2,xx+sx*t/c2],order=1,mode='nearest');mn=np.minimum(mn,(E2+np.tan(el)*t+.6-v)/t);t*=1.045;t+=c2*.5
sh=np.clip(mn*55+.5,0,1);sh=ni.zoom(sh,2,order=1);sh=1-(1-sh)*ed;ao=1+(ao-1)*ed
nx,ny=-gx*EX,-gy*EX;l=np.sqrt(nx*nx+ny*ny+1)
Image.fromarray((c*255).clip(0,255).astype(np.uint8)).save('tex/P_day.jpg',quality=92)
Image.fromarray(np.stack([(nx/l*.5+.5)*255,(-ny/l*.5+.5)*255,sh*255],-1).clip(0,255).astype(np.uint8)).save('tex/P_ns.png')
Image.fromarray((ao/1.15*255).clip(0,255).astype(np.uint8)).save('tex/P_ao.jpg',quality=92)
n=821;yy=np.linspace(0,N-1,n);ni.map_coordinates(ni.gaussian_filter(e,4.2),np.meshgrid(yy,yy,indexing='ij'),order=1).astype(np.float32).tofile('tex/P_h.bin')
json.dump(dict(n=n,half=HALF/1000,h0=h0,ex=EX,sun=[float(sx*np.cos(el)),float(np.sin(el)),float(sy*np.cos(el))]),open('tex/hero.json','w'))
lam=np.clip((nx*sx*np.cos(el)+ny*sy*np.cos(el)+np.sin(el))/l,0,1)*sh
I=(c*ao[...,None]*(lam[...,None]*np.array([2.6,1.9,1.2])+np.array([.22,.28,.4])));Image.fromarray((I.clip(0,1)**.6*255).astype(np.uint8)).resize((1600,1600)).save('/tmp/h.jpg')
m=e[1200:2900,1200:2900];print('h0',h0,'max near',e.max())
