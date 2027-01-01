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
# --- version 2
i_=s.index("const carG=MG([");j_=s.index(",carI=inst(",i_)
s=s[:i_]+r"""const xsh=(pts,w,bv)=>{const h=new THREE.Shape(pts.map(p=>new THREE.Vector2(p[0],p[1])));const g=new THREE.ExtrudeGeometry(h,{depth:w,bevelEnabled:true,bevelSize:bv,bevelThickness:bv,bevelSegments:3});g.translate(0,0,-w/2);return g};
const carG=MG([tint(xsh([[-4.4,.9],[-4.5,2.2],[-4.1,2.75],[-2.9,2.9],[1.9,2.85],[3.9,2.45],[4.5,2.0],[4.5,.9]],3.7,.18),'#ffffff'),tint(xsh([[-3.2,2.9],[-2.2,4.25],[.7,4.3],[2.2,2.9]],3.3,.10),'#11171d'),tint(xsh([[-2.2,4.32],[-1.9,4.52],[.4,4.55],[.75,4.35]],3.2,.12),'#ffffff'),...[-1,1].flatMap(z=>[tint(B(.22,1.45,.10,-.75,2.9,z*1.80),'#ffffff'),tint(B(4.4,.12,.08,-.4,1.75,z*2.06),'#8a8d90'),tint(B(.5,.34,.55,1.5,3.0,z*2.15),'#ffffff'),tint(B(.22,.5,.95,4.62,1.75,z*1.32),'#fff6da'),tint(B(.2,.5,.95,-4.66,1.95,z*1.32),'#d8180c')]),tint(B(.16,.55,1.5,4.66,1.1,0),'#15181b'),tint(B(.14,.45,1.2,-4.68,1.25,0),'#e9e6d8'),...[[-2.8,1.95],[2.8,1.95],[-2.8,-1.95],[2.8,-1.95]].flatMap(([x,z])=>[tint(Cy(1,1,.62,20).rotateX(Math.PI/2).translate(x,1,z),'#0c0c0d'),tint(Cy(.58,.58,.66,14).rotateX(Math.PI/2).translate(x,1,z),'#a5a8ab')])])"""+s[j_:]
r("let BANK=0,HILL=0,","let CARVE=0,RUB=0,SINK=0,BANK=0,HILL=0,")
r("const[a,b,c]=dist(x,y,p,q);const f=","const[a0_,b,c]=dist(x,y,p,q);let a=a0_;const f=")
r("let h=f(a,6.5,.32)+(a>0?(N-.5)*3*cl(a/20):0);","let h=f(a,6.5,.32)+(a>0?(N-.5)*3*cl(a/20):0);if(CARVE>0&&a<25.5&&a>-90){const dx=x-B0[0],dz=y-B0[1],tt=Math.abs(dx*BT[0]+dz*BT[1]),nn=dx*BN[0]+dz*BN[1];if(nn>-150&&tt<330){const w=1-ss(250,330,tt);h=lp(h,Math.min(h,Math.max(-26,-1.2-(25.5-a)*1.1)),w);if(RUB>0&&nn>-22&&nn<70&&tt<74)h=Math.max(h,lp(-14,nn<2?5.6:5.6-(nn-2)*.205,RUB*(1-ss(44,70,tt)))+(N-.5)*2.4)}}")
r(" let r=c>-90?"," let r=SINK*-1+(c>-90?");r("lp(.55,.16,q))+(c>0?(N-.5)*2:0):-26;","lp(.55,.16,q))+(c>0?(N-.5)*2:0):-26);")
r("+BANK.toFixed(2)+HILL.toFixed(1);if(key","+BANK.toFixed(2)+HILL.toFixed(1)+CARVE+RUB.toFixed(2)+SINK.toFixed(1);if(key")
r("lastL=key;","lastL=key;LP=[p,q];")
r("let sn=0,sl=0;","let sn=0,sl=0;const SHLOG=[];")
r("{if(sn>=SN)return;const c=1+ch,","{if(sn>=SN)return;SHLOG.push({x,z,hd,s,oars:oars?1:0});const c=1+ch,")
r("tyr0:[10,12]","tyr0:[10,12]") if "tyr0:[10,12]" in s else None
r("alexo:[1],","alexo:[1],laf:[14,14],lap:[14,14],ears0:[4],four0:[2],ride0:[2],peek0:[6],bab0:[60,400],babs0:[8,20],")
r("(hit?1-.84*br:1)*al","(hit&&BRT>-.02?.001:1)*al");r("hit?br*.3:0,hit?br*.05*Math.sin(i):0","0,0");r("5-(hit?br*4:0)","5")
# fleets with sea between the ships
r("X=50+c*62+(h-.5)*30+(r%2)*30,Z=(si===28?690:560)+r*74+hash(i,72)*30-(t-A[18])*15","X=50+c*88+(h-.5)*8+(r%2)*44,Z=(si===28?690:560)+r*98+hash(i,72)*10-(t-A[18])*15")
r("Math.PI/2+(hash(i,77)-.5)*.55,t+h*3","Math.PI/2+(hash(i,77)-.5)*.10,t+h*3")
r("for(let i=0;i<84;i++){const a=i/84*TAU+t*.012,","for(let i=0;i<60;i++){const a=i/60*TAU+t*.012,");r("a0=i/84*TAU+A[20]*.012","a0=i/60*TAU+A[20]*.012")
r("X=520+(i%8)*50+hash(i,6)*20","X=520+(i%8)*82+hash(i,6)*6")
r("for(let i=0;i<34;i++){const a=i/34*TAU,X=185*1.55","for(let i=0;i<22;i++){const a=i/22*TAU+.1,X=185*1.55");r("ship(X,Z,-a-1.2,t+i","if(Z<-150&&X>-60||X>120&&Math.abs(Z)<130||((q)=>q[0]>0&&q[0]<165&&Math.abs(q[1])<245)(toNT(X,Z)))continue;ship(X,Z,Math.atan2(-270*1.5*Math.cos(a),-185*1.55*Math.sin(a)),t+i")
# rams stand in the water and strike exactly on the face of the wall
r("sl_=si===32?(t-sh[0])*5-10:6,[X,Z]=bp(si>=34?64+Math.abs(i-3)*8:52+Math.abs(off)*Math.abs(off)*.0016,off+sl_+(si>=33&&i===3?0:0))","sl_=6,bt_=t-A[22]-.8,rn_=ramAt(off+sl_),back_=bt_>0?ss(.35,2.8,bt_)*27:0,[X,Z]=bp(rn_+back_,off+sl_)")
r("const m=((t*.42+i*.37)%1),out=m<.62?-7*ss(0,.62,m):lp(-7,8,ss(.62,.74,m))","const m=((t*.42+i*.37)%1),free_=48-44+.2,main=si===33&&i===3,out=main?(bt_<-.24?-9*ss(-1.8,-.4,bt_):bt_<.02?lp(-9,free_+1,cl((bt_+.24)/.26)**2):lp(free_+1,-2,ss(.3,1.6,bt_))):m<.62?lp(free_,-8,ss(0,.62,m)):lp(-8,free_,cl((m-.62)/.11)**2)")
r("const h=(m-.72)/.24;","const h=main?-1:(m-.73)/.24;");r("[X+(45)*c,Z-45*s_]","[X+48*c,Z-48*s_]")
r("const bt=t-A[22]-.8;dbI.visible=bt>0&&t<A[26]-.4;if(bt>0&&dbI.visible){","const bt=t-A[22]-.8;if(si<=36)rubble(bt);else BRT=-1;dbI.visible=false;if(bt>0&&bt<1.8)for(let i=0;i<9;i++){const w=wp(6.8+i*.38,-1.8),q=Math.max(0,bt-.15-hash(i,3)*.35);if(WT-27*q*q>6)man(q?'fall0':'arch0',w[0],WT-27*q*q,w[1],w[2]+q,0,1,q*1.5*(i%2?1:-1),-q*1.8)}if(0){")
r("function update(t){","function update(t){RUB=t>A[22]+.8&&t<A[26]?rubLand(t-A[22]-.8):0;BRT=t>A[22]-3&&t<A[26]?t-A[22]-.8:-1;")
# old shots may be seen from another camera
r("function update(t){","function updateOld(t){")
r("e=CONT[si]||CONT[si-1]?ss(0,1,u):lp(u,ss(0,1,u),.45),V=(a,b)=>a.map((v,k)=>lp(v,b[k],e)),cp=V(sh[1],sh[3]),ctg=V(sh[2],sh[4]),fv=lp(sh[5],sh[6],e),sp=sh[7];","sq=CAMO||sh,e=CAMO?CAMO.e:CONT[si]||CONT[si-1]?ss(0,1,u):lp(u,ss(0,1,u),.45),V=(a,b)=>a.map((v,k)=>lp(v,b[k],e)),cp=V(sq[1],sq[3]),ctg=V(sq[2],sq[4]),fv=lp(sq[5],sq[6],e),sp=sq[7];")
r("cam.near=sh[10];cam.updateP","cam.near=sq[10]||sh[10];cam.updateP")
r("GU.ex.value=l.ex*(1+fl*.25)*(1-ss(DUR-.9,DUR-.05,t))","GU.ex.value=l.ex*(1+fl*.25)")
r("function reflect(){",open(R+'src/03/world.js').read()+open(R+'src/03/fix2.js').read()+open(R+'src/03/shots.js').read()+"\nfunction reflect(){")
r("window.draw=t=>{const nw=update(t);","window.draw=t=>{const nw=update(t);R.clippingPlanes=[];")
r("reflect();R.setRenderTarget(rt);R.render(scene,cam);","if(MODE==='uw'){water.visible=false}else reflect();if(MODE==='sec')R.clippingPlanes=[new THREE.Plane(new THREE.Vector3(0,0,-1),.05)];R.setRenderTarget(rt);R.render(scene,cam);R.clippingPlanes=[];water.visible=true;")
r("fl:SKU.fl};\nconst water","fl:SKU.fl,cut:{value:0}};\nconst water")
r("uniform float t,rain,chop,amb,fl;uniform vec3 sd,sc,deep,shal;","uniform float t,rain,chop,amb,fl,cut;uniform vec3 sd,sc,deep,shal;")
r("void main(){vec3 V=cameraPosition-w;","void main(){if(cut>.5&&w.z>0.)discard;vec3 V=cameraPosition-w;")
open(R+'videos/03-tyre-full/scene.js','w').write(s)
