"""Assembles videos/03-tyre-full/scene.js = the approved v2 world + additions + the timeline of the full film."""
import re
R='/home/claude/history-3d-engine/';s=open(R+'videos/02-tyre/scene.js').read()
def r(a,b,n=None):
    global s
    assert a in s,a[:90]
    s=s.replace(a,b) if n is None else s.replace(a,b,n)
r("const T=await (await fetch('timing.json')).json(),","const FT=await (await fetch('timing.json')).json(),FD=FT[FT.length-1].b+6.2,T=await (await fetch('old_timing.json')).json(),")
r("const U={uWet:{value:0}","let BANK=0,HILL=0,CAMO=null;const U={uCau:{value:0},uWet:{value:0}")
r("uniform float uS,uWet,uTime,uLamp;","uniform float uS,uWet,uTime,uLamp,uCau;")
r(" ${extra||''}\n"," if(uCau>0.){vec2 q_=vWP.xz*.13;float ca=0.;for(int i=0;i<3;i++){float fi=float(i);q_+=vec2(sin(q_.y*1.7+uTime*.8+fi),cos(q_.x*1.6-uTime*.7+fi*2.));ca+=1./(abs(sin(q_.x+q_.y))*5.+.42);}diffuseColor.rgb*=mix(1.,.52+.27*ca,uCau*step(.05,wn.y));}\n ${extra||''}\n")
# ground: hidden sand bank and the hill of the last scene
r("return Math.max(h,m,r)}","if(HILL>0)m+=HILL*Math.exp(-(((x-985)/95)**2)-((y/420)**2))*(.9+.2*N);if(BANK>0&&Math.abs(y)<260)r=Math.max(r,-26+18.5*BANK*ss(248,330,x)*ss(760,660,x)*Math.exp(-((y/95)**2))*(.93+.07*Math.sin(x*.021))+N*1.2);return Math.max(h,m,r)}")
r("+g.toFixed(2);if(key","+g.toFixed(2)+BANK.toFixed(2)+HILL.toFixed(1);if(key")
r("run:[34,120],","run:[34,120],dive:[10,20],persw:[14],herow:[2],cut:[3],haul:[30,40],burn:[12,12],hamr:[14],pour0:[8,12],king0:[1],kingp:[1],seer0:[2],parm0:[1],env0:[5],persn0:[3],perst0:[10],stat0:[1],kneel0:[30,40],alexo:[1],")
r("alexw:[2],herald0:[4],fall0:[4]","alexw:[2],herald0:[4],fall0:[8]")
r("const CAP={march:[46,1000]","const CAP={march:[70,1000]")
# ships that roll and sink
r("sails=1,oars=1}={}","sails=1,oars=1,dy=0,roll=0,pit=0}={}");r("*.8*c,rx=Math.sin(t*1.05+seed*3)*.035*c,rz=Math.sin(t*1.2+seed)*.045*c","*.8*c+dy,rx=Math.sin(t*1.05+seed*3)*.035*c+roll,rz=Math.sin(t*1.2+seed)*.045*c+pit")
r("smoke=sprites(1500,false),glow=sprites(1700,true)","smoke=sprites(1800,false),glow=sprites(3600,true)")
r("if(oars&&ch<3&&","if(oars&&ch>-.45&&ch<3&&")
r(".86*litW,.22*(1-k))}}",".86*litW,.22*(1-k)*Math.min(1,k*7))}}")
# old shots may be seen from another camera
r("function update(t){","function updateOld(t){")
r("e=CONT[si]||CONT[si-1]?ss(0,1,u):lp(u,ss(0,1,u),.45),V=(a,b)=>a.map((v,k)=>lp(v,b[k],e)),cp=V(sh[1],sh[3]),ctg=V(sh[2],sh[4]),fv=lp(sh[5],sh[6],e),sp=sh[7];","sq=CAMO||sh,e=CAMO?CAMO.e:CONT[si]||CONT[si-1]?ss(0,1,u):lp(u,ss(0,1,u),.45),V=(a,b)=>a.map((v,k)=>lp(v,b[k],e)),cp=V(sq[1],sq[3]),ctg=V(sq[2],sq[4]),fv=lp(sq[5],sq[6],e),sp=sq[7];")
r("cam.near=sh[10];cam.updateP","cam.near=sq[10]||sh[10];cam.updateP")
r("GU.ex.value=l.ex*(1+fl*.25)*(1-ss(DUR-.9,DUR-.05,t))","GU.ex.value=l.ex*(1+fl*.25)")
r("function reflect(){",open(R+'src/03/world.js').read()+open(R+'src/03/shots.js').read()+"\nfunction reflect(){")
r("window.draw=t=>{const nw=update(t);","window.draw=t=>{const nw=update(t);R.clippingPlanes=[];")
r("reflect();R.setRenderTarget(rt);R.render(scene,cam);","if(MODE==='uw'){water.visible=false}else reflect();if(MODE==='sec')R.clippingPlanes=[new THREE.Plane(new THREE.Vector3(0,0,-1),.05)];R.setRenderTarget(rt);R.render(scene,cam);R.clippingPlanes=[];water.visible=true;")
r("fl:SKU.fl};\nconst water","fl:SKU.fl,cut:{value:0}};\nconst water")
r("uniform float t,rain,chop,amb,fl;uniform vec3 sd,sc,deep,shal;","uniform float t,rain,chop,amb,fl,cut;uniform vec3 sd,sc,deep,shal;")
r("void main(){vec3 V=cameraPosition-w;","void main(){if(cut>.5&&w.z>0.)discard;vec3 V=cameraPosition-w;")
open(R+'videos/03-tyre-full/scene.js','w').write(s)
