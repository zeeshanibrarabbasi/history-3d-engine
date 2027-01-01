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
# foam and dust fade out at the water line instead of being cut by it
r("varying float s;void main(){k=c;u=position.xy;s=p.x+p.z;","varying float s;varying vec2 yr;void main(){k=c;u=position.xy;s=p.x+p.z;yr=vec2(p.y+position.y*p.w*length(vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]))*abs(viewMatrix[1][1]),cameraPosition.y>0.?p.w:0.);")
r("fragmentShader:NG+`varying vec4 k;varying vec2 u;varying float s;","fragmentShader:NG+`varying vec4 k;varying vec2 u;varying float s;varying vec2 yr;")
r("gl_FragColor=vec4(k.rgb,k.a*a);}`}));m.frustumCulled","${add?'':'if(yr.y>0.)a*=smoothstep(0.,yr.y*.55,yr.x);'}gl_FragColor=vec4(k.rgb,k.a*a);}`}));m.frustumCulled")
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
r("(hit?1-.84*br:1)*al","(hit&&BRT>-3.9?.001:1)*al");r("hit?br*.3:0,hit?br*.05*Math.sin(i):0","0,0");r("5-(hit?br*4:0)","5")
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
r("function update(t){","function update(t){RUB=t>A[22]+.8&&t<A[26]?rubLand(t-A[22]-.8):0;BRT=t>=A[22]-.35&&t<A[26]?t-A[22]-.8:-9;")
# --- version 3: people stand on things
i_=s.index("let nearD=95;function man(");j_=s.index("\n",i_);s=s[:i_]+"let nearD=95;"+s[j_:]
r("add(x,y,z,ry,ph,s,rx,rz,t){if(this.i>=this.cap)return false;put(this.m,this.i,x,y,z,ry,s,s,s,rx,rz);","add(x,y,z,ry,ph,s,rx,rz,t,M){if(this.i>=this.cap)return false;if(M)this.m.setMatrixAt(this.i,M);else put(this.m,this.i,x,y,z,ry,s,s,s,rx,rz);")
r("SHLOG.push({x,z,hd,s,oars:oars?1:0});","const SL_={x,z,hd,s,oars:oars?1:0,dy};SHLOG.push(SL_);")
r("put(SH.hull,sn,x,y,z,hd,s,s,s,rx,rz);","put(SH.hull,sn,x,y,z,hd,s,s,s,rx,rz);SL_.M=O.matrix.clone();")
r("for(let i=0;i<7;i++)for(const b of[-2.7,2.7]){const[X,Z]=at(-15+i*4.6,b);man('row',X,y+3.4*s,Z,hd+Math.PI,(o/6.283+.25)%1,.56*s,0,0)}","for(let i=0;i<7;i++)for(const b of[-2.7,2.7]){const[X,Z]=at(-15+i*4.6,b);man('row',X,y+3.4*s,Z,hd+Math.PI,(o/6.283+.25)%1,.56*s,0,0,{sh:SL_,a:-15+i*4.6,b,seat:3.4})}")
r("man('guard0',X,y+(6+.5*(i<2))*s,Z,hd,0,.62*s)","man('guard0',X,y+6*s,Z,hd,0,.62*s,0,0,{sh:SL_,a:16-i*3.1,b:(i%2)*3-1.5})")
r("for(const k in CR)CR[k].forEach(c=>c.end());","flushMen(window.STEST);for(const k in CR)CR[k].forEach(c=>c.end());")
# --- version 4: the people on the road walk in a long loop, out with a load and back with empty hands: nobody appears, vanishes or is pushed along
r("const p=t<A[7]?1-past:key(t,","const pOf=t=>t<A[7]?1-past:key(t,");r(",[A[21]+2.6,1]);\n const q=",",[A[21]+2.6,1]),p=pOf(t);\n const q=")
r("if(building){const n=si===14?64:90","if(building){const xs=Math.max(X0(pOf(sh[0])),X0(pOf(sh.end-.01)))+14,L=985-xs,T_=t-sh[0];const n=Math.min(170,Math.round(2*L/6.6));for(let i=0;i<n;i++){const r_=3.6+hash(i,22)*12.5,P=2*L+Math.PI*r_;let d=((i+hash(i,21)*.6)/n*P+T_*9.4)%P;let X,Z,h_,k_='carry';if(d<L){X=985-d;Z=r_;h_=Math.PI}else if(d<L+Math.PI*r_){const a=(d-L)/r_;X=xs-Math.sin(a)*r_*.8;Z=Math.cos(a)*r_;h_=Math.PI-a;if(a>1.3)k_='march'}else{X=xs+d-L-Math.PI*r_;Z=-r_;h_=0;k_='march'}if(camD(X,Z)<9)continue;man(k_,X,gh_(X,Z,p,q),Z,h_,0,.92+.11*hash(i,25))}}\n if(0){const n=si===14?64:90")
r("X=725+((i*9.7-t*8.5)%150+150)%150,Z=","X=772+((i*9.7)%170)-(t-sh[0])*8.5,Z=")
r("man('march',XX,gh_(XX,Z,p,q)","man('run',XX,gh_(XX,Z,p,q)");r("gh_(X,0,p,q),(i-3.5)*9,","gh_(X,0,p,q),(i-3.5)*6.2,")
r("X+Math.max(0,a)*1.4","X+Math.max(0,a)*.85");r("V_=9.2,hy=","V_=10.6,hy=")
r("const X=296+(i%9)*8.4,Z=((i*5)%7-3)*6.4;","const w_=i%3,X=w_?300+(i%9)*9-(t-sh[0]-1.7)*8:296+(i%9)*8.4,Z=((i*5)%7-3)*6.4+(w_?3.2:0);");r("i%3===0?Math.PI:hash(i,2)*6,","Math.PI,")
# the men on the wall that will break are there from the first picture, then fall; the crew of the fire ship jumps into the sea
r("let fI=0,fP=[0,30,0];","let fI=0,fP=[0,30,0],onW_=0;")
r("for(let i=0;i<26;i++){const uu=2.4+i*.5;if(br>.02&&uu>6.6&&uu<10.4)continue;","onW_=si<35;for(let i=0;i<26;i++){const uu=2.4+i*.5;if(uu>6.6&&uu<10.4)continue;")
r("if(bt>0&&bt<1.8)for(let i=0;i<9;i++)","if(onW_&&bt<1.8)for(let i=0;i<9;i++)")
r("const[x,z]=at(a,b);man(k==='arch0'?'tyr3':k,x,8.2","const q_=t-(SHOTS[20].end-1.5+i*.16);if(q_>0){const sd_=b>0?1:-1,[x,z]=at(a+q_*2,b+sd_*(q_*11)),y=9.5+10*q_-27*q_*q_;if(y>-4)man('fall0',x,y,z,hd+r,0,.8,sd_*q_*1.6,-q_*.8);else splash(x,z,(q_-.93)/.8,i,.6);return}const[x,z]=at(a,b);man(k==='arch0'?'tyr3':k,x,8.2")
# --- version 4 of the picture
import os
LOOKJS=open(R+'src/03/look.js').read().replace('__DOF__',open(R+'src/03/dof.json').read() if os.path.exists(R+'src/03/dof.json') else '{}')
r("// ---------- cues\n",LOOKJS+"\n// ---------- cues\n")
i=s.index("function flames(");j=s.index(" if(sm)for(let i=0;i<9;i++)",i)
s=s[:i]+"""function flames(x,y,z,r,h,k,t,sd,n=12,sm=1){if(k<=0)return;fireS.T=t;const N=Math.round(n*1.15);for(let i=0;i<N;i++){const a=hash(i,sd),b=hash(sd,i),q=i/N,R_=Math.sqrt(a)*r*.95,A=b*6.283,e=1-.45*Math.sqrt(a);fireS.add(x+Math.cos(A)*R_,y-1.2,z+Math.sin(A)*R_,r*(.50+.30*hash(i,sd+5)),h*e*(.62+.38*hash(i,sd+3))*(.25+.75*Math.min(1,k))*(.94+.06*Math.sin(t*6+i*2)),hash(i,sd+9)+i*.13,Math.min(1,k*1.5))}glow.add(x,y+h*.3,z,r*3.4,1.5,.48,.09,.16*k*(.92+.08*Math.sin(t*13+sd)));
"""+s[j:]
r("z+(b-.5)*r*3+Math.sin(t*2+i*2)*5,.7,6,2.1,.4,k*(1-q))","z+(b-.5)*r*3+Math.sin(t*2+i*2)*5,.26,7,2.3,.4,k*(1-q)*Math.min(1,q*8))")
r("glow.add(x,y,z,1.7,7,3.1,.8,f);glow.add(x,y-1,z,12,.9,.34,.08,.28*f)","fireS.add(x,y-1.1,z,1.05,4.2*(.9+.1*f),i*.37+x*.13,Math.min(1,e));fireS.add(x+.1,y-.9,z+.1,.8,3.2,i*.71+z*.17,Math.min(1,e));glow.add(x,y+.4,z,7,1.1,.42,.09,.20*f)")
r("9*(1-im)+2,2.6,.9*(1-im),.14,(1-im)*.55)","2.4*(1-im)+1.2,1.6,.5*(1-im),.08,(1-im)*.20);if(i<30)fireS.add(x0+(h-.3)*58*r,6+g*46*r,(g-.5)*74*r+5,7+6*h,(16+12*g)*(1-.5*im),h*.9+g,Math.min(1,im*9)*(1-im)*(1-im)*1.2)");r("*120*r,.9,7,2.6,.5,1-im)","*120*r,.34,7,2.6,.5,1-im)")
s=s.replace("smoke.begin();glow.begin();","smoke.begin();glow.begin();fireS.begin(t);").replace("smoke.end();glow.end();","smoke.end();glow.end();fireS.end();")
r("pass(mxM,hdr);","lookPass();");r("window.draw=t=>{const nw=update(t);","let TNOW=0;window.draw=t=>{const nw=update(TNOW=t);")
r("roughness:.38,metalness:.85}),SN)","roughness:.66,metalness:.45}),SN)")
r("clamp(vRM.x+.16*(nq(vOP*3.)-.4),.16,1.)","clamp(vRM.x+.16*(nq(vOP*3.)-.4),.46,1.)")
s=s.replace("Math.hypot(x-cam.position.x,z-cam.position.z)<420","camD(x,z)<430")
# light on the sea floor: a net of soft cells instead of long rings
i=s.index("if(uCau>0.){vec2 q_=vWP.xz*.13;");j=s.index("uCau*step(.05,wn.y));}",i);s=s[:i]+"if(uCau>0.){vec3 q_=vec3(vWP.xz*.075,uTime*.33);mat3 m_=mat3(-2.,-1.,2.,3.,-2.,1.,1.,2.,2.);vec3 a_=q_*m_*.5,b_=a_*m_*.4,c_=b_*m_*.3;float ca=pow(min(min(length(.5-fract(a_)),length(.5-fract(b_))),length(.5-fract(c_))),5.)*26.;diffuseColor.rgb*=mix(1.,.78+.85*min(ca,2.2),"+s[j:]
# ships at rest have their oars in; the ram sits on a keel beam
r("hd,oars?s:.001,s,s,rx,rz)","hd,oars?s:.001,oars?s:.001,oars?s:.001,rx,rz)")
r("const w=[Cy(.6,.85,40,8,0,4,0),","const w=[B(17,2,1.9,20,.5,0).rotateZ(.035),B(2.2,9,1.7,26.4,1.6,0),Cy(.6,.85,40,8,0,4,0),")
r("new THREE.ConeGeometry(1.2,7,6).rotateZ(-Math.PI/2).translate(29,1.2,0)","new THREE.ConeGeometry(1.35,6,6).rotateZ(-Math.PI/2).translate(30.6,2.0,0)")
# cars of one side drive at one speed
r("sp_=17+hash(i,2)*5,","sp_=s>0?19:17.5,")
r("float metalnessFactor=vRM.y*.92;","float metalnessFactor=vRM.y*.80;")
r("b(frt,frt2,1,0);b(frt2,frt,0,1);","for(const[s_,d_,x_,y_]of[[frt,frt2,1,0],[frt2,frt,0,1]]){fbM.uniforms.a.value=s_.texture;fbM.uniforms.d.value.set(x_/FW,y_/FH);pass(fbM,d_)}")
# the storm of the gap: five rows wade in from the ships, nobody runs over the water
r("hy=(n,X,Z)=>Math.max(1.3,gh(X,Z)+.2+2.2*Math.exp(-(n*n)/110));for(let i=0;i<50;i++)","hy=(n,X,Z)=>Math.max(-2.5,gh(X,Z)+.2+2.2*Math.exp(-(n*n)/110));for(let i=0;i<32;i++)")
r("n=27+row*13+(hash(i,4)-.5)*4-s_*V_;if(row===0&&Math.abs(lat)<8)continue;","n=27+row*6.4+(hash(i,4)-.5)*2-s_*V_;if(row===0&&Math.abs(lat)<8||row>1&&Math.abs(lat-5)<8)continue;")
r("if(WT-27*q*q>6)man(","if(WT-27*q*q>1)man(")
# the road rolls out, it does not switch on
r("road.visible=lpI.visible=lbI.visible=carI.visible=md>.12;","road.visible=lpI.visible=lbI.visible=md>.10;carI.visible=md>.6;{const g_=ss(.10,.55,md),n_=road.geometry.index.count/6,w_=Math.round(n_*g_);road.geometry.setDrawRange(0,w_*6);lpI.count=lbI.count=Math.max(0,Math.min(60,Math.floor(60*g_)-1))}")
# soldiers stand in the aisle, not between the rowers
r("for(let i=0;i<crew;i++){const[X,Z]=at(16-i*3.1,(i%2)*3-1.5);man('guard0',X,y+6*s,Z,hd,0,.62*s,0,0,{sh:SL_,a:16-i*3.1,b:(i%2)*3-1.5})}","for(let i=0;i<crew;i++){const a_=16.5-i*3-(i>4?2.2:0),[X,Z]=at(a_,0);man('guard0',X,y+6*s,Z,hd,0,.62*s,0,0,{sh:SL_,a:a_,b:0})}")
r("if(Math.abs(X-322)<16&&Math.abs(Math.abs(Z)-17)<13)continue;","if(Math.abs(X-322)<16&&Math.abs(Math.abs(Z)-17)<13)continue;{let bad=0;for(let k=0;k<i;k++)if(Math.hypot(X-lp(300,420,hash(k,1)),Z-(hash(k,2)-.5)*42)<3.2)bad=1;if(bad)continue}")
# arrows that come at the lens spread and thin out, they do not pile up in front of it
r("O.scale.setScalar(1.05);O.updateMatrix();arI.setMatrixAt(i,O.matrix);O.rotation.order","if(up)O.position.z+=(r[2]-.5)*26*k;O.scale.setScalar(1.05*Math.max(.001,ss(26,95,O.position.distanceTo(cam.position))));O.updateMatrix();arI.setMatrixAt(i,O.matrix);O.rotation.order")
# last look at 24 pictures a second: nothing jumps between two frames
s=s.replace("(1-q*1.2)*ss(x0-1,x0+5,r[0])","(1-q*1.2)*(1-ss(.13,.28,q))*ss(x0-1,x0+5,r[0])")
r("RUB=t>A[22]+.8&&t<A[26]?","RUB=t>A[22]+.8&&t<A[26]-.5?");r("BRT=t>=A[22]-.35&&t<A[26]?","BRT=t>=A[22]-.35&&t<A[26]-.5?")
r("const X=w[0]+38*s,Y=WT+3+5*s-26*s*s;","const X=w[0]-3.6+38*s+3.6*ss(0,.35,s),Y=WT+.2+2.8*ss(0,.3,s)+5*s-26*s*s;")
r("7,2.3,.4,k*(1-q)*Math.min(1,q*8))","7,2.3,.4,k*(1-q)*Math.min(1,q*8)*ss(16,42,Math.hypot(x-cam.position.x,z-cam.position.z)*.8+q*4))")
r("const CAP={","const CAP={fallm:[4],")
r("const CAP={fallm:[4],","const CAP0={fallm:[4],");r("},CR={};","},CR={},CAP={};for(const k in CAP0)CAP[k]=CAP0[k].map((c,i)=>i?Math.round(c*1.8):Math.round(c*1.6)+2);CAP.row=[64,900];CAP.env0=[22];CAP.hamr=[24];CAP.pour0=[22];CAP.haul&&(CAP.haul[0]+=14);")
# old shots may be seen from another camera
r("function update(t){","function updateOld(t){")
r("e=CONT[si]||CONT[si-1]?ss(0,1,u):lp(u,ss(0,1,u),.45),V=(a,b)=>a.map((v,k)=>lp(v,b[k],e)),cp=V(sh[1],sh[3]),ctg=V(sh[2],sh[4]),fv=lp(sh[5],sh[6],e),sp=sh[7];","sq=CAMO||sh,e=CAMO?CAMO.e:CONT[si]||CONT[si-1]?ss(0,1,u):lp(u,ss(0,1,u),.45),V=(a,b)=>a.map((v,k)=>lp(v,b[k],e)),cp=V(sq[1],sq[3]),ctg=V(sq[2],sq[4]),fv=lp(sq[5],sq[6],e),sp=sq[7];")
r("cam.near=sh[10];cam.updateP","cam.near=sq[10]||sh[10];cam.updateP")
r("GU.ex.value=l.ex*(1+fl*.25)*(1-ss(DUR-.9,DUR-.05,t))","GU.ex.value=l.ex*(1+fl*.25)")
r("function reflect(){",open(R+'src/03/world.js').read()+open(R+'src/03/fix2.js').read()+open(R+'src/03/stand.js').read()+open(R+'src/03/shots.js').read()+"\nfunction reflect(){")
r("window.draw=t=>{const nw=update(TNOW=t);","window.draw=t=>{const nw=update(TNOW=t);R.clippingPlanes=[];")
r("reflect();R.setRenderTarget(rt);R.render(scene,cam);","if(MODE==='uw'){water.visible=false}else reflect();if(MODE==='sec')R.clippingPlanes=[new THREE.Plane(new THREE.Vector3(0,0,-1),.05)];R.setRenderTarget(rt);R.render(scene,cam);R.clippingPlanes=[];water.visible=true;")
r("fl:SKU.fl};\nconst water","fl:SKU.fl,cut:{value:0}};\nconst water")
r("uniform float t,rain,chop,amb,fl;uniform vec3 sd,sc,deep,shal;","uniform float t,rain,chop,amb,fl,cut;uniform vec3 sd,sc,deep,shal;")
r("void main(){vec3 V=cameraPosition-w;","void main(){if(cut>.5&&w.z>0.)discard;vec3 V=cameraPosition-w;")
open(R+'videos/03-tyre-full/scene.js','w').write(s)
