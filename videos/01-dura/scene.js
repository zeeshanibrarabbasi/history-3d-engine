import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const Q=new URLSearchParams(location.search),W=+(Q.get('w')||1920),H=+(Q.get('h')||1080);
const T=await (await fetch('/videos/01-dura/timing.json')).json();
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setSize(W,H,false);document.body.appendChild(R.domElement);
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.NoToneMapping;R.outputColorSpace=THREE.LinearSRGBColorSpace;R.info.autoReset=false;
// ---------- helpers
let sd=7;const rnd=()=>{sd=(sd*1664525+1013904223)>>>0;return sd/4294967296},ru=(a,b)=>a+(b-a)*rnd(),pick=a=>a[Math.floor(rnd()*a.length)];
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},lp=(a,b,t)=>a+(b-a)*t;
const C=h=>new THREE.Color().setStyle(h,THREE.SRGBColorSpace).convertSRGBToLinear?new THREE.Color(h):0;
const hash=(i,j)=>{let n=Math.imul(i,374761393)+Math.imul(j,668265263);n=Math.imul(n^(n>>>13),1274126177);return((n^(n>>>16))>>>0)/4294967296};
function pn(x,y,p){const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);const m=(a)=>((a%p)+p)%p;return lp(lp(hash(m(i),m(j)),hash(m(i+1),m(j)),u),lp(hash(m(i),m(j+1)),hash(m(i+1),m(j+1)),u),v)}
const fb=(x,y,p,o=4)=>{let s=0,a=.5;for(let k=0;k<o;k++){s+=a*pn(x,y,p);x*=2;y*=2;p*=2;a*=.5}return s};
// ---------- PBR textures: RG normal, B albedo, A roughness (all generated)
function tex(fn,str=3,n=512){const h=new Float32Array(n*n),al=new Float32Array(n*n),ro=new Float32Array(n*n);
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){const r=fn(i/n,j/n);h[j*n+i]=r[0];al[j*n+i]=r[1];ro[j*n+i]=r[2]}
 const d=new Uint8Array(n*n*4),g=(i,j)=>h[((j+n)%n)*n+((i+n)%n)];
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=(j*n+i)*4;let dx=(g(i-1,j)-g(i+1,j))*str,dy=(g(i,j-1)-g(i,j+1))*str;const l=Math.hypot(dx,dy,1);d[k]=127.5+127.5*dx/l;d[k+1]=127.5+127.5*dy/l;d[k+2]=255*cl(al[j*n+i]);d[k+3]=255*cl(ro[j*n+i])}
 const t=new THREE.DataTexture(d,n,n,THREE.RGBAFormat);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t}
const blocks=(rows,cols,gap)=>(u,v)=>{const r=Math.floor(v*rows),o=(r%2)*.5,cx=u*cols+o,c=Math.floor(cx),fx=cx-c,fy=v*rows-r,cc=c%cols;const e=Math.min(Math.min(fx,1-fx)/cols*rows,Math.min(fy,1-fy));const b=ss(0,gap,e),n=fb(u*8,v*8,8,5),k=hash(cc+7,r+3);return[b*.55+n*.45*b+k*.12,(.50+.32*k+.3*(n-.5))*(.42+.58*b),.95-.18*b*n]};
const TX={stone:tex(blocks(8,4,.10),5),
 plaster:tex((u,v)=>{const n=fb(u*6,v*6,6,6),c=Math.abs(fb(u*4+9,v*4,4,5)-.48),k=ss(0,.012,c);return[n*.5+k*.12,.62+.5*(n-.45)-(1-k)*.14,.88]},4),
 tile:tex((u,v)=>{const c=u*14,r=v*10,fx=c%1,fy=r%1,k=hash(Math.floor(c)%14,Math.floor(r)%10);return[Math.sin(Math.PI*fx)*.7+(1-fy)*.35,(.45+.45*k)*(.45+.55*Math.sin(Math.PI*fx))*(.65+.35*ss(0,.15,fy)),.78]},5),
 wood:tex((u,v)=>{const c=u*8,k=Math.floor(c)%8,fx=c%1,g=fb(u*48+k*5,v*4,48,3),b=ss(0,.08,Math.min(fx,1-fx));return[b*.6+g*.3,(.4+.35*hash(k,4)+.4*(g-.4))*(.35+.65*b),.82]},5),
 sand:tex((u,v)=>{const w=fb(u*4,v*4,4,3),r=.5+.5*Math.sin((v*24+w*5)*6.2832),n=fb(u*16,v*16,16,4);return[r*.14+n*.4,.66+.36*(n-.45)+.06*r,.94]},3),
 rock:tex((u,v)=>{const a=1-Math.abs(2*fb(u*5,v*5,5,6)-.95)*1.6,n=fb(u*24,v*24,24,3);return[a*.9+n*.2,.35+.4*a+.2*n,.86]},6),
 conc:tex((u,v)=>{const n=fb(u*5,v*5,5,5);return[n*.25,.8+.25*(n-.5),.75]},2)};
const U={uWet:{value:0},uTime:{value:0},uLamp:{value:0}};
function mat(t,s,o={},extra){const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:1,metalness:0,...o});m.onBeforeCompile=sh=>{sh.uniforms.uT={value:TX[t]};sh.uniforms.uS={value:s};Object.assign(sh.uniforms,U);
 sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;varying float vId;').replace('#include <begin_vertex>',`#include <begin_vertex>
 vec4 wp_=vec4(transformed,1.);vId=0.;
 #ifdef USE_INSTANCING
 wp_=instanceMatrix*wp_;vId=fract(dot(instanceMatrix[3].xz,vec2(.137,.0713)));
 #endif
 vWP=(modelMatrix*wp_).xyz;`);
 sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;varying float vId;uniform sampler2D uT;uniform float uS,uWet,uTime,uLamp;\nfloat h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}').replace('#include <normal_fragment_maps>',`
 vec3 wn=normalize((vec4(normal,0.)*viewMatrix).xyz),an=abs(wn),dx=dFdx(vWP),dy=dFdy(vWP),Ta,Ba;vec2 uvp,gx,gy;
 if(an.y>an.x&&an.y>an.z){uvp=vWP.xz;gx=dx.xz;gy=dy.xz;Ta=vec3(1,0,0);Ba=vec3(0,0,1);}
 else if(an.x>an.z){uvp=vWP.zy;gx=dx.zy;gy=dy.zy;Ta=vec3(0,0,1);Ba=vec3(0,1,0);}
 else{uvp=vWP.xy;gx=dx.xy;gy=dy.xy;Ta=vec3(1,0,0);Ba=vec3(0,1,0);}
 vec4 tx=textureGrad(uT,uvp*uS,gx*uS,gy*uS);vec2 nn=tx.xy*2.-1.;
 float mac=textureGrad(uT,uvp*uS*.13,gx*uS*.13,gy*uS*.13).z;
 diffuseColor.rgb*=tx.z*1.45*(.72+.45*mac);roughnessFactor=tx.w;
 wn=normalize(wn+(Ta*nn.x+Ba*nn.y)*.9);
 float wt=uWet*(.55+.45*step(.6,an.y));diffuseColor.rgb*=1.-.45*wt;roughnessFactor=mix(roughnessFactor,.42,wt);
 ${extra||''}
 normal=normalize((viewMatrix*vec4(wn,0.)).xyz);`);};m.customProgramCacheKey=()=>t+s+(extra?extra.length:0);return m}
const M={stone:mat('stone',1/22),plaster:mat('plaster',1/16),tile:mat('tile',1/11,{color:0xb5502c}),wood:mat('wood',1/9,{color:0x9a6a40}),rock:mat('rock',1/20,{color:0xd8bd94}),marble:mat('conc',1/14,{color:0xf3e8d2}),
 land:mat('sand',1/26,{vertexColors:true}),
 modern:mat('conc',1/18,{},`float side=1.-step(.6,an.y);vec2 wc=vec2(uvp.x/3.4,uvp.y/3.3),ce=floor(wc),fr=fract(wc);float win=side*step(.2,fr.x)*step(fr.x,.8)*step(.28,fr.y)*step(fr.y,.82);float far=smoothstep(1.6,.5,length(gx)+length(gy));win*=mix(.35,1.,far);float on=step(.80,h2(ce+floor(vId*97.)));
 diffuseColor.rgb*=.62;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.03,.045,.06),win);roughnessFactor=mix(roughnessFactor,.12,win);totalEmissiveRadiance+=win*on*uLamp*vec3(1.6,.86,.36)*1.7;`)};
const lamp=new THREE.MeshBasicMaterial({color:0xffffff}),dark=new THREE.MeshStandardMaterial({color:0x1b1210,roughness:.9});
const solid=(c,r=.8,m=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m,vertexColors:true});
const scene=new THREE.Scene(),ancient=new THREE.Group(),newer=new THREE.Group();scene.add(ancient,newer);
// geometry kit
const B=(w,h,d,x=0,y=0,z=0,ry=0)=>{const g=new THREE.BoxGeometry(w,h,d);g.translate(0,h/2,0);if(ry)g.rotateY(ry);g.translate(x,y,z);return g};
const Cy=(a,b,h,n,x=0,y=0,z=0)=>{const g=new THREE.CylinderGeometry(a,b,h,n);g.translate(x,h/2+y,z);return g};
const MG=a=>mergeGeometries(a.map(g=>g.index?g.toNonIndexed():g));
const tint=(g,c)=>{g=g.index?g.toNonIndexed():g;const k=new THREE.Color(c),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++){a[i*3]=k.r;a[i*3+1]=k.g;a[i*3+2]=k.b}g=g.index?g.toNonIndexed():g;g.setAttribute('color',new THREE.BufferAttribute(a,3));return g};
const O=new THREE.Object3D();
function inst(g,m,n,p=ancient,cast=true){const k=new THREE.InstancedMesh(g,m,n);k.castShadow=cast;k.receiveShadow=true;k.frustumCulled=false;p.add(k);return k}
function put(k,i,x,y,z,ry=0,sx=1,sy=1,sz=1,rx=0,rz=0){O.position.set(x,y,z);O.rotation.set(rx,ry,rz);O.scale.set(sx,sy,sz);O.updateMatrix();k.setMatrixAt(i,O.matrix)}
function prism(w,h,d,x,y,z){const s=new THREE.Shape([new THREE.Vector2(-w/2,0),new THREE.Vector2(w/2,0),new THREE.Vector2(0,h)]);const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false});g.deleteAttribute('uv');g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(g.attributes.position.count*2),2));g.translate(x,y,z-d/2);return g}
// ================= VIDEO 1: DURA-EUROPOS =================
const V=(x,y,z)=>new THREE.Vector3(x,y,z),TAU=Math.PI*2,_c=new THREE.Color();
const ext=new THREE.Group(),cut=new THREE.Group(),inn=new THREE.Group(),room=new THREE.Group();scene.add(ext,cut,inn,room);
const n2=(x,y)=>fb(x/90+50,y/90+50,1024,4),n3=(x,y)=>fb(x/14+80,y/14+80,1024,3);
Object.assign(M,{brick:mat('stone',1/15,{color:0xd9b98c}),glyph:mat('conc',1/14,{color:0xead9b8}),earth:mat('rock',1/30,{color:0x9a6f48}),fill:mat('sand',1/22,{color:0xb98a58}),cave:mat('rock',1/9,{color:0x9c7450,side:2})});
// ---------- soldiers with moving legs and arms
const Sph=(r,x,y,z,sx=1,sy=1,sz=1,a=10,b=8)=>{const g=new THREE.SphereGeometry(r,a,b);g.scale(sx,sy,sz);g.translate(x,y,z);return g};
const Cap=(r,l,x,y,z,rx=0,rz=0)=>{const g=new THREE.CapsuleGeometry(r,l,3,8);g.rotateX(rx);g.rotateZ(rz);g.translate(x,y,z);return g};
const helmR=()=>[tint(new THREE.SphereGeometry(1.02,14,8,0,TAU,0,1.75).translate(0,9.62,0),'#8f6a34'),tint(Cy(1.12,1.2,.28,14,0,9.3,0),'#6b4b20'),tint(B(.5,1.05,.16,.62,8.5,.72),'#85602c'),tint(B(.5,1.05,.16,.62,8.5,-.72),'#85602c'),tint(B(.7,.8,1.5,-.95,8.6,0),'#85602c')];
const helmP=()=>[tint(new THREE.SphereGeometry(1.02,14,8,0,TAU,0,1.7).scale(1,1.5,1).translate(0,9.5,0),'#747a7f'),tint(B(2.3,.34,.34,0,10.6,0).scale(1,1,1),'#957640'),tint(Cy(1.08,1.14,.4,14,0,9.25,0),'#957640')];
function kit(P){const cl_=P?'#33405f':'#7d2a1e',mail=P?'#62605c':'#6b6660',skin='#9c6b47';
 const body=[tint(Cap(1.35,2.1,0,6.3,0),mail),tint(Cy(1.35,1.95,2.2,10,0,3.1,0),cl_),tint(Cy(1.42,1.42,.4,10,0,4.9,0),'#5a3a20'),tint(Sph(.8,0,7.55,0,1.1,.75,2.15),mail),tint(Cap(.42,.5,0,8.3,0),skin),tint(Sph(.86,.06,9.1,0,.95,1.1,.9),skin),tint(B(.35,.3,.3,.8,8.9,0),skin),...(P?helmP():helmR())];
 if(!P){const ck=new THREE.CylinderGeometry(1.35,2.1,5.4,30,5,true,Math.PI*1.1,Math.PI*.8);{const q=ck.attributes.position;for(let i=0;i<q.count;i++){const a=Math.atan2(q.getZ(i),q.getX(i)),k=1+.10*Math.sin(a*9)*(1-(q.getY(i)+2.7)/5.4);q.setX(i,q.getX(i)*k-.12);q.setZ(i,q.getZ(i)*k)}ck.computeVertexNormals()}ck.translate(0,5.3,0);body.push(tint(ck,'#65201a'))}
 const leg=[tint(Cap(.5,1.35,0,-1.05,0),P?'#5b4630':cl_),tint(Cap(.4,1.3,0,-2.7,0),P?'#5b4630':skin),tint(B(1.35,.5,.75,.28,-4,0),'#4a2f1b')];
 const arm=[tint(Cap(.44,1.25,0,-.75,0),mail),tint(Cap(.34,1.2,.62,-1.95,0,0,1.02),skin),tint(Sph(.36,1.3,-2.35,0),skin)];
 const sh=(()=>{const g=new THREE.CylinderGeometry(2.1,2.1,.28,20);g.scale(1,1,1.5);g.rotateZ(Math.PI/2);g.rotateX(Math.PI/2);const b=Sph(.55,.2,0,0,.7,1,1),r=new THREE.TorusGeometry(2.1,.13,5,22);r.scale(1,1.5,1);r.rotateY(Math.PI/2);return[tint(g,P?'#6a4a2a':'#8a2f22'),tint(b,'#96743a'),tint(r,'#96743a')]})();
 const sp=[tint(Cy(.13,.13,17,5,0,-7,0),'#6b4428'),tint(new THREE.ConeGeometry(.34,1.8,5).translate(0,10.9,0),'#dfe2e4')];return{body:MG(body),leg:MG(leg),arm:MG(arm),shield:MG(sh),spear:MG(sp)}}
const KR=kit(0),KP=kit(1),mk_=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.72,metalness:.18,side:2});
const m0=new THREE.Matrix4(),m1=new THREE.Matrix4(),e_=new THREE.Euler(),q_=new THREE.Quaternion(),one=V(1,1,1);
class Crowd{constructor(n,P,par){this.n=n;const K=P?KP:KR;this.p={};for(const k of['body','leg','arm','shield','spear'])this.p[k]=inst(K[k],mk_,k=='leg'||k=='arm'?n*2:n,par);this.i=0}
 begin(){this.i=0}
 sub(k,i,x,y,z,rx,ry,rz){q_.setFromEuler(e_.set(rx,ry,rz,'YXZ'));m1.compose(V(x,y,z),q_,one);m1.premultiply(m0);this.p[k].setMatrixAt(i,m1)}
 add(x,y,z,ry,o={}){const i=this.i;if(i>=this.n)return;this.i++;const s=o.s||1,w=o.walk||0,a=Math.sin((o.t||0)*6.5+(o.ph||0)*6.28)*w,lean=o.lean||0,bob=Math.abs(Math.cos((o.t||0)*6.5+(o.ph||0)*6.28))*.28*w;
  q_.setFromEuler(e_.set(0,ry,-lean*.5,'YXZ'));m0.compose(V(x,y+bob*s,z),q_,V(s,s,s));this.p.body.setMatrixAt(i,m0);
  this.sub('leg',i*2,0,4.3,.62,0,0,a*.55+lean*.5);this.sub('leg',i*2+1,0,4.3,-.62,0,0,-a*.55+lean*.5);
  const ar=o.arm===undefined?-a*.45+.35:o.arm,al=o.arm2===undefined?.75:o.arm2;this.sub('arm',i*2,0,7.75,1.55,0,0,ar);this.sub('arm',i*2+1,0,7.75,-1.55,0,0,al);
  if(o.shield!==0)this.sub('shield',i,1.75,5.9,-1.5,0,-.35,0);else this.sub('shield',i,0,-900,0,0,0,0);if(o.spear)this.sub('spear',i,1.3,5.6,1.8,0,0,o.sa||0);else this.sub('spear',i,0,-900,0,0,0,0)}
 end(){for(const k in this.p){this.p[k].count=k=='leg'||k=='arm'?this.i*2:this.i;this.p[k].instanceMatrix.needsUpdate=true}}}
// ---------- exterior: plateau, cliff, two ravines, river
const PH=90,cliff=z=>545+34*Math.sin(z/130)+16*Math.sin(z/47+2);
function gH(x,z,pit=0){const N=n2(x,z);let h=PH+(N-.5)*(x<-40?16:3)*ss(0,120,Math.abs(x+20));if(x<-900)h+=Math.pow((-x-900)/1500,1.3)*90*n2(x*.18,z*.18);
 for(const s of[-1,1]){const c=s*(392+x*.03+22*Math.sin(x/90+s)),w=(34+Math.max(0,x)*.12)*(1+.3*(N-.5)),k=ss(w*1.55,w*.35,Math.abs(z-c))*ss(-210,240,x);h=lp(h,lp(PH,-4,ss(-150,600,x)),k)}
 const d=x-cliff(z)+(N-.5)*50;if(d>0)h=Math.min(h,lp(PH,1.5,ss(0,85,d))+(N-.5)*16*(1-ss(0,130,d)));
 if(x>690&&x<1010)h=Math.min(h,lp(4,-14,Math.min(ss(690,735,x),ss(1010,950,x))));if(x>=1010)h=3+(N-.4)*10;
 if(pit&&x>-60&&x<cliff(z)-10&&Math.abs(z)<350){const gx=Math.floor(x/19),gz=Math.floor(z/19),px=(gx+.5+(hash(gx,gz)-.5)*.6)*19,pz=(gz+.5+(hash(gz,gx+9)-.5)*.6)*19,r=5+4*hash(gx+3,gz),dd=Math.hypot(x-px,z-pz);if(hash(gx,gz+77)<.8*pit)h+=dd<r?-7*(1-(dd/r)**2):2.2*ss(r*1.7,r,dd)}
 return h}
const NX=480,NZ=380,wx=u=>{const v=u*2-1;return 260+v*560+Math.pow(Math.abs(v),4)*Math.sign(v)*3200},wz=u=>{const v=u*2-1;return v*520+Math.pow(Math.abs(v),4)*Math.sign(v)*3000};
const lg=new THREE.BufferGeometry(),lpA=new Float32Array(NX*NZ*3),lcA=new Float32Array(NX*NZ*3);{const ix=[];for(let j=0;j<NZ;j++)for(let i=0;i<NX;i++){const k=j*NX+i;lpA[k*3]=wx(i/(NX-1));lpA[k*3+2]=wz(j/(NZ-1));if(i<NX-1&&j<NZ-1)ix.push(k,k+NX,k+1,k+1,k+NX,k+NX+1)}lg.setIndex(ix);lg.setAttribute('position',new THREE.BufferAttribute(lpA,3));lg.setAttribute('color',new THREE.BufferAttribute(lcA,3))}
const HN=384,HX0=560,HX1=1160,HY0=-900,HY1=900,hd=new Float32Array(HN*HN),ht=new THREE.DataTexture(hd,HN,HN,THREE.RedFormat,THREE.FloatType);ht.magFilter=ht.minFilter=THREE.LinearFilter;R.getContext().getExtension('OES_texture_float_linear');
const land=new THREE.Mesh(lg,mat('sand',1/26,{vertexColors:true}));land.receiveShadow=land.castShadow=true;land.frustumCulled=false;ext.add(land);let lastL=-1;
function setLand(pit){if(pit===lastL)return;lastL=pit;const a=new THREE.Color('#d6bc94'),b=new THREE.Color('#a88b6a'),c=new THREE.Color('#c6aa84'),g=new THREE.Color('#6d7a3f'),k=new THREE.Color();
 for(let i=0;i<NX*NZ;i++){const x=lpA[i*3],z=lpA[i*3+2],h=gH(x,z,pit),e=Math.abs(gH(x+5,z)-h)+Math.abs(gH(x,z+5)-h);lpA[i*3+1]=h;k.copy(a).lerp(c,n3(x,z));k.lerp(b,ss(1,6,e));if(x>1000||(x>640&&h<8))k.lerp(g,.75);if(pit)k.multiplyScalar(.9);lcA[i*3]=k.r;lcA[i*3+1]=k.g;lcA[i*3+2]=k.b}
 lg.attributes.position.needsUpdate=lg.attributes.color.needsUpdate=true;lg.computeVertexNormals();for(let j=0;j<HN;j++)for(let i=0;i<HN;i++)hd[j*HN+i]=gH(lp(HX0,HX1,i/(HN-1)),lp(HY0,HY1,j/(HN-1)));ht.needsUpdate=true}
// west wall, towers, main gate
const segG=(()=>{const a=[B(9,27,31),B(10.4,3,31),B(10.4,1.2,31,0,24,0)];for(let i=0;i<5;i++)a.push(B(2.4,4,3.4,-3.4,27,-12.4+i*6.2));for(let i=-1;i<2;i+=2)a.push(B(1.6,21,3,-5,0,i*7.5));return MG(a)})();
const twG=(()=>{const a=[B(24,40,22),B(26,3,24),B(26,2.4,24,0,37.6,0)];for(let i=0;i<4;i++)for(const s of[-1,1]){a.push(B(3.4,4.4,2.2,-10+i*6.7,40,s*10.9),B(2.2,4.4,3.2,s*11.9,40,-9+i*6))}return MG(a)})(),twL=MG([[-12.1,20,0,1],[-12.1,29,-5,1],[-12.1,29,5,1],[0,29,11.1,0],[0,29,-11.1,0]].map(([x,y,z,a])=>B(a?.5:1.7,3.6,a?1.7:.5,x,y,z)));
const ZS=[];for(let z=-330;z<=330;z+=30)ZS.push(z);const TZ=[-330,-240,-150,-28,28,120,210,330];const wallI=inst(segG,M.brick,ZS.length,ext),twI=inst(twG,M.brick,TZ.length,ext),twLi=inst(twL,lamp,TZ.length,ext,false);
for(let i=0;i<TZ.length;i++)twLi.setColorAt(i,new THREE.Color(1,1,1));const gate=new THREE.Mesh(MG([B(13,9,34,0,24,0),B(1.2,18,17,-5,0,0)]),M.wood);gate.castShadow=true;ext.add(gate);const gA=new THREE.Mesh(MG([B(14,33,8,0,0,-13),B(14,33,8,0,0,13),B(15,8,34,0,25,0)]),M.brick);gA.castShadow=gA.receiveShadow=true;ext.add(gA);
// houses
const win=(L,w,d,h,n)=>{for(const[s,a]of[[1,0],[-1,0],[1,1],[-1,1]])for(let i=0;i<n;i++){const o=(i-(n-1)/2)*(w/(n+.4));if(a)L.push(B(.5,2.2,1.4,s*(w/2+.02),h,o));else L.push(B(1.4,2.2,.5,o,h,s*(d/2+.02)))}},par=(w,d,y,t=1,h=1.4)=>[B(w+.6,h,t,0,y,d/2),B(w+.6,h,t,0,y,-d/2),B(t,h,d,w/2,y,0),B(t,h,d,-w/2,y,0)];
const HV=[];for(const v of[0,1,2]){const w=[],o=[],l=[];if(v==0){for(const[x,z,a,b]of[[0,-7,20,6],[0,7,20,6],[-7,0,6,20],[7,0,6,20]])w.push(B(a,11,b,x,0,z),B(a+.4,1.3,.8,x,11,z+b/2),B(a+.4,1.3,.8,x,11,z-b/2));win(l,20,20,5.5,3)}if(v==1){w.push(B(17,10,21),...par(17,21,10),B(8,7,9,-4,10,-5),...par(8,9,17,.7,1).map(g=>g.translate(-4,0,-5)));win(l,17,21,5,3)}if(v==2){w.push(B(21,12,16),...par(21,16,12));win(l,21,16,6,3);o.push(B(.5,6,.5,-7,12,5),B(.5,6,.5,3,12,5),B(12,.4,7,-2,18,3))}
 for(let i=-3;i<=3;i++)o.push(B(.6,.6,22,i*2.9,8.7,0));HV.push({w:MG(w),o:MG(o),l:MG(l)})}
const HL=[];for(let gx=34;gx<510;gx+=29)for(let gz=-318;gz<=318;gz+=29){if(Math.abs(gz)<12)continue;const x=gx+ru(-2,2),z=gz+ru(-2,2);if(x<cliff(z)-34&&gH(x,z)>PH-6&&!(Math.abs(x-250)<44&&Math.abs(z-60)<48))HL.push({x,z,v:Math.floor(rnd()*3),r:Math.floor(rnd()*4)*Math.PI/2,ph:rnd(),hh:ru(.85,1.25),c:pick(['#e9cfa0','#dcb988','#f0dcb4','#cda776','#e4c596'])})}
const hI=[0,1,2].map(v=>{const L=HL.filter(h=>h.v==v),k={L,w:inst(HV[v].w,M.plaster,L.length,ext),o:inst(HV[v].o,M.wood,L.length,ext),l:inst(HV[v].l,lamp,L.length,ext,false)};L.forEach((h,i)=>{k.w.setColorAt(i,new THREE.Color(h.c));k.l.setColorAt(i,new THREE.Color(0,0,0))});return k});
const tem=(()=>{const a=[B(70,3,72),B(62,3,64,0,3,0),B(30,22,40,6,6,0),B(56,2,60,0,30,0),...par(56,60,32,1.4,2.4)];for(let i=0;i<7;i++)for(const x of[-25,25])a.push(Cy(1.7,2.1,22,14,x,7,-27+i*9),B(5,1.6,5,x,28.6,-27+i*9));return new THREE.Mesh(MG(a),M.glyph)})();tem.position.set(250,PH,60);tem.castShadow=tem.receiveShadow=true;ext.add(tem);
const mound=new THREE.Mesh((()=>{const s=new THREE.Shape([[3,0],[3,22],[13,21],[42,0]].map(p=>new THREE.Vector2(...p)));const g=new THREE.ExtrudeGeometry(s,{depth:640,bevelEnabled:false,steps:90});const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);if(y>1)p.setY(i,y+(n3(x*3,z)-.5)*5)}g.translate(0,0,-320);g.computeVertexNormals();return g})(),M.fill);mound.castShadow=mound.receiveShadow=true;ext.add(mound);
const glac=new THREE.Mesh((()=>{const s=new THREE.Shape([[-3,0],[-3,16],[-7,15],[-27,0]].map(p=>new THREE.Vector2(...p)));const g=new THREE.ExtrudeGeometry(s,{depth:640,bevelEnabled:false,steps:90});g.translate(0,0,-320);g.computeVertexNormals();return g})(),M.brick);glac.castShadow=glac.receiveShadow=true;ext.add(glac);
const ramp=new THREE.Mesh((()=>{const s=new THREE.Shape([[0,0],[0,25],[-92,0]].map(p=>new THREE.Vector2(...p)));const g=new THREE.ExtrudeGeometry(s,{depth:36,bevelEnabled:false,steps:8});g.translate(-7,0,-18);return g})(),M.brick);ramp.castShadow=ramp.receiveShadow=true;ext.add(ramp);
const army=new Crowd(1500,1,ext),gar=new Crowd(260,0,ext);
const rockG=(()=>{const g=new THREE.IcosahedronGeometry(1,1),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=.78+.4*hash(Math.round(x*50),Math.round(y*50+z*170));p.setXYZ(i,x*k,y*k*.8,z*k)}g.computeVertexNormals();return g})();
// ---------- the cutaway: 1 m = about 6 units, front face at z = 0
const PG=[[-265,-2],[-185,-46],[34,-46]],RG=[[122,-2],[52,-21],[-38,-21]],HH=7.2;const CUU={a:{value:0},b:{value:0},c:{value:0},sq:{value:0},gl:{value:0}};
const seg=(p,q)=>`sg(p,vec2(${p[0]}.,${p[1]}.),vec2(${q[0]}.,${q[1]}.)`;
const face=new THREE.Mesh(new THREE.PlaneGeometry(900,170,1,1).translate(0,-85,0),mat('rock',1/58,{color:0x7c5a3c},''));{const ob=face.material.onBeforeCompile;face.material.onBeforeCompile=sh=>{ob(sh);Object.assign(sh.uniforms,{uA:CUU.a,uB:CUU.b,uC:CUU.c,uSq:CUU.sq,uGl:CUU.gl});
 sh.fragmentShader=sh.fragmentShader.replace('#include <common>',`#include <common>
 uniform float uA,uB,uC,uSq,uGl;float cn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=fract(sin(dot(i,vec2(127.1,311.7)))*43758.5),b=fract(sin(dot(i+vec2(1,0),vec2(127.1,311.7)))*43758.5),c=fract(sin(dot(i+vec2(0,1),vec2(127.1,311.7)))*43758.5),d=fract(sin(dot(i+1.,vec2(127.1,311.7)))*43758.5);return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);}
 float sg(vec2 p,vec2 a,vec2 b,float k){if(k<=0.)return 99.;vec2 d=b-a;float h=clamp(dot(p-a,d)/dot(d,d),0.,min(k,1.));vec2 q=p-a-d*h;return max(abs(q.y)-${HH},abs(q.x)-3.);}
 float cave(vec2 p){float w=(cn(p*.35)-.5)*2.2;float A=min(${seg(PG[0],PG[1])},uA*2.8),${seg(PG[1],PG[2])},(uA-.357)*1.555));A+=uSq*smoothstep(40.,24.,abs(p.x-14.))*11.;float Bb=min(${seg(RG[0],RG[1])},uB*2.2),${seg(RG[1],RG[2])},(uB-.455)*1.835));float C=uC>0.?max(abs(p.x+38.)-6.,abs(p.y+33.)-13.*uC):99.;return min(min(A,Bb),C)+w;}`).replace('#include <map_fragment>',`#include <map_fragment>
 float cv_=cave(vWP.xy);if(cv_<0.)discard;float st=cn(vec2(vWP.x*.012,vWP.y*.16+cn(vWP.xy*.02)*3.));diffuseColor.rgb*=mix(vec3(.55,.46,.42),vec3(1.3,1.1,.86),smoothstep(.25,.75,st))*(.8+.4*cn(vWP.xy*.09));diffuseColor.rgb*=mix(1.,.72,smoothstep(-20.,-150.,vWP.y));diffuseColor.rgb*=.5+.5*smoothstep(0.,4.,cv_);`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
 totalEmissiveRadiance+=uGl*vec3(1.5,.8,.25)*smoothstep(1.6,0.,cv_);`)};face.material.customProgramCacheKey=()=>'cutface'}
face.receiveShadow=true;cut.add(face);
const back=new THREE.Mesh(new THREE.BoxGeometry(900,170,2).translate(0,-86,-26),M.earth);back.receiveShadow=true;cut.add(back);const top=new THREE.Mesh((()=>{const g=new THREE.PlaneGeometry(1600,620,220,90).rotateX(-Math.PI/2).translate(0,0,-310),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i);p.setY(i,(n2(x*2,z*2)-.5)*5*ss(0,-60,z))}g.computeVertexNormals();return g})(),mat('sand',1/26,{color:0xd9b27c}));top.receiveShadow=true;cut.add(top);
const cw=new THREE.Group();cut.add(cw);{const a=[B(16,44,420,0,0,-210),B(18,2,420,0,40,-210)];for(let i=0;i<34;i++)a.push(B(4,6,6,-6,44,-6-i*12.3));const w=new THREE.Mesh(MG(a),M.brick);const t=[B(50,66,46,6,0,-52),B(54,4,50,6,62,-52)];for(let i=0;i<5;i++)for(const s of[-1,1])t.push(B(6,7,4,-15+i*10.5,66,-52+s*23),B(4,7,6,6+s*25,66,-72+i*10));const tw=new THREE.Mesh(MG(t),M.brick);const tl=new THREE.Mesh(MG([B(3,7,.6,-6,40,-28.8),B(3,7,.6,16,40,-28.8),B(.6,7,3,-19.2,34,-52)]),new THREE.MeshBasicMaterial({color:0xffffff}));cw.tl=tl;cw.add(w,tw,tl);cw.traverse(o=>{o.castShadow=o.receiveShadow=true})}
const wedge=(pts,d,m)=>{const g=new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(p=>new THREE.Vector2(...p))),{depth:d,bevelEnabled:false,steps:30});g.translate(0,0,-d);const o=new THREE.Mesh(g,m);o.castShadow=o.receiveShadow=true;cut.add(o);return o};
const cE=wedge([[8,0],[8,36],[30,34],[104,0]],400,M.fill),cG=wedge([[-8,0],[-8,27],[-15,25],[-56,0]],400,M.brick);
// room swallowed by the earth
const paint=(()=>{const c=document.createElement('canvas');c.width=1024;c.height=512;const g=c.getContext('2d'),r=(a,x,y,w,h)=>{g.fillStyle=a;g.fillRect(x,y,w,h)};r('#d9b98a',0,0,1024,512);r('#8e2a1e',0,0,1024,46);r('#274a78',0,46,1024,14);r('#8e2a1e',0,440,1024,72);r('#e3c55a',0,430,1024,10);
 for(let i=0;i<8;i++){const x=i*128;r('#6f1f18',x,60,16,370);r('#e3c55a',x+16,60,4,370);const m=x+72;if(i%2){r(['#2d5a8c','#5d7a3a','#a8482c','#2d5a8c'][i>>1],x+24,66,96,358);g.fillStyle='#e8d6a8';g.beginPath();g.arc(m,150,30,0,7);g.fill();for(let k=0;k<9;k++){g.save();g.translate(m,150);g.rotate(k*TAU/9);r('#c9952f',30,-4,16,8);g.restore()}for(let k=0;k<4;k++){g.strokeStyle='#e8d6a8';g.lineWidth=7;g.beginPath();g.arc(m,300+k*26,34-k*4,Math.PI,0);g.stroke()}}else{r('#c98a4a',x+24,66,96,358);r('#5a3a20',m-5,210,10,200);g.fillStyle='#3f6b3a';for(let k=0;k<7;k++){g.save();g.translate(m,205);g.rotate(-Math.PI+k*Math.PI/6);g.beginPath();g.ellipse(26,0,30,8,0,0,7);g.fill();g.restore()}g.fillStyle='#a8322a';for(let k=0;k<4;k++){g.beginPath();g.arc(m-18+k*12,222,6,0,7);g.fill()}}}
 for(let i=0;i<2600;i++){g.fillStyle=`rgba(${rnd()<.5?'60,35,20':'240,215,170'},${rnd()*.16})`;g.beginPath();g.arc(rnd()*1024,rnd()*512,rnd()*7,0,7);g.fill()}g.globalCompositeOperation='saturation';r('rgba(120,110,100,.55)',0,0,1024,512);g.globalCompositeOperation='multiply';r('#cbb08c',0,0,1024,512);g.globalCompositeOperation='source-over';for(let i=0;i<150;i++){g.fillStyle=`rgba(${186+rnd()*20},${158+rnd()*16},${122+rnd()*14},${.35+rnd()*.5})`;g.beginPath();let x=rnd()*1024,y=rnd()*512;g.moveTo(x,y);for(let k=0;k<7;k++)g.lineTo(x+(rnd()-.5)*46,y+(rnd()-.5)*34);g.fill()}for(let i=0;i<26;i++){g.strokeStyle='rgba(60,42,30,.55)';g.lineWidth=.8+rnd();g.beginPath();let x=rnd()*1024,y=rnd()*512;g.moveTo(x,y);for(let k=0;k<9;k++){x+=(rnd()-.5)*50;y+=rnd()*30;g.lineTo(x,y)}g.stroke()}const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=THREE.RepeatWrapping;return t})();
const pmat=new THREE.MeshStandardMaterial({map:paint,roughness:.92});
{const w=new THREE.Mesh(new THREE.PlaneGeometry(150,58).translate(0,29,-46),pmat),l=new THREE.Mesh(new THREE.PlaneGeometry(92,58).rotateY(Math.PI/2).translate(-75,29,0),pmat),r=new THREE.Mesh(new THREE.PlaneGeometry(92,58).rotateY(-Math.PI/2).translate(75,29,0),pmat),f=new THREE.Mesh(B(150,1,140,0,-1,20),M.fill),bn=new THREE.Mesh(MG([B(150,3,6,0,0,-43),B(150,5.5,4,0,0,-45),B(6,3,92,-72,0,0),B(6,3,92,72,0,0)]),mat('plaster',1/16,{color:0xb99a70}));const cl2=new THREE.Mesh(MG([-60,-36,-12,12,36,60].flatMap(x=>[B(4,4,92,x,56,0)])),M.wood);room.add(w,l,r,f,bn,cl2);room.traverse(o=>{o.castShadow=o.receiveShadow=true})}
const rfG=new THREE.PlaneGeometry(150,150,70,70).rotateX(-Math.PI/2),rFill=new THREE.Mesh(rfG,M.fill);rFill.receiveShadow=rFill.castShadow=true;room.add(rFill);const rCr=new Crowd(8,0,room);
function setFill(k,dig=0){const p=rfG.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),n=n3(x*2+9,z*2);let h=k*62-14+(n-.5)*7+(1-k)*18*Math.exp(-((x-30)**2+(z-25)**2)/900)*ss(0,.2,k)-(z+46)*.10;if(dig)h-=dig*ss(52,18,Math.abs(x+10))*(ss(30,-46,z))*44;p.setY(i,h)}p.needsUpdate=true;rfG.computeVertexNormals()}
// props, crews and the shields in the tunnels
const post=MG([B(1.7,13.2,1.7,0,-6.6,-3),B(1.7,13.2,1.7,0,-6.6,-17),B(2.2,1.7,18,0,5.4,-10)]),pI=inst(post,M.wood,30,cut),rI=inst(post,M.wood,12,cut);const cP=new Crowd(30,1,cut),cR=new Crowd(40,0,cut),cTop=new Crowd(420,1,cut);
const shG=(()=>{const g=new THREE.CylinderGeometry(3.4,3.4,.5,24);g.scale(1,1,1.5);const r=new THREE.TorusGeometry(3.4,.2,6,28).rotateX(Math.PI/2).scale(1,1,1.5);return MG([tint(g,'#8a2f22'),tint(Sph(.9,0,.3,0,1,.6,1),'#a37f42'),tint(r,'#a37f42')])})(),shM=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.6,metalness:.1,emissive:0xffa040,emissiveIntensity:0});
const pile=inst(shG,shM,26,cut),PIL=[];for(let i=0;i<26;i++){const l=i<9?0:i<17?1:i<23?2:3;PIL.push([-18+ru(-9,9)*(1-l*.2),-27.6+l*2.6+ru(-.3,.3),-9+ru(-6,6)*(1-l*.15),ru(-.35,.35),ru(0,6),ru(-.35,.35)])}
// town behind the cutaway
const ch=inst(HV[1].w,mat('plaster',1/24,{color:0xb8935f}),40,cut);for(let i=0;i<40;i++)put(ch,i,135+(i%8)*34+ru(-4,4),0,-40-Math.floor(i/8)*46+ru(-4,4),pick([0,1.57]),1.5,1.7,1.5);
// ---------- inside the tunnel
const TL=190;const tube=new THREE.Mesh((()=>{const g=new THREE.CylinderGeometry(1,1,TL,40,150,true).rotateZ(Math.PI/2),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),a=Math.atan2(p.getZ(i),p.getY(i)),c=Math.cos(a),s=Math.sin(a),k=Math.pow(Math.pow(Math.abs(c),5)+Math.pow(Math.abs(s),5),-.2),r=1+(fb(x/7+40,a*2.2+30,1024,4)-.5)*.42;p.setXYZ(i,x,c*k*7.1*(c<0?1:r)+7+(c<-.7?(n3(x*5,s*60)-.5)*.9:0),s*k*6.6*r)}g.computeVertexNormals();return g})(),M.cave);tube.receiveShadow=true;inn.add(tube);
const endw=new THREE.Mesh(new THREE.CircleGeometry(14,20).rotateY(-Math.PI/2).translate(TL/2-3,7,0),M.cave);inn.add(endw);const ip=inst(MG([B(1.5,13,1.5,0,0,-5.4),B(1.5,13,1.5,0,0,5.4),B(1.9,1.5,13,0,12.2,0)]),M.wood,14,inn);for(let i=0;i<14;i++)put(ip,i,-85+i*13,0,0,ru(-.05,.05),1,1,1,ru(-.02,.02));
const iS=inst(shG,shM,30,inn),IS=[];for(let i=0;i<30;i++){const l=Math.floor(i/9);IS.push([40+ru(-9,9)*(1-l*.22),1+l*1.9+ru(-.2,.3),ru(-3.6,3.6)*(1-l*.2),ru(-.5,.5),ru(0,6),ru(-.5,.5)])}IS.push();
const hR=new THREE.InstancedMesh(MG(helmR()).translate(0,-8.4,0),mk_,12),hP=new THREE.Mesh(MG(helmP()).translate(0,-9.1,0),mk_);hR.castShadow=hP.castShadow=true;hR.frustumCulled=false;inn.add(hR,hP);for(let i=0;i<12;i++)put(hR,i,24+ru(-4,14),.5,ru(-4.6,4.6),ru(0,6),1.1,1.1,1.1,ru(-.9,.9),ru(-.9,.9));hP.position.set(-14,.5,2);hP.rotation.set(.35,2.4,.7);hP.scale.setScalar(1.25);
const coin=inst(new THREE.CylinderGeometry(.42,.42,.09,14),new THREE.MeshStandardMaterial({color:0xe8c06a,metalness:.95,roughness:.28}),26,inn);for(let i=0;i<26;i++)put(coin,i,15+ru(-2.6,2.6),.45+ru(0,.18),ru(-2.4,2.4),0,1,1,1,ru(-.5,.5),ru(-.5,.5));
const cry=inst(new THREE.OctahedronGeometry(1,0),new THREE.MeshStandardMaterial({color:0xf2d21c,roughness:.18}),130,inn);for(let i=0;i<130;i++){const a=ru(0,6.28),r=ru(0,3)*(i<30?1:1.6);put(cry,i,-34+Math.cos(a)*r,.35,Math.sin(a)*r+1.5,ru(0,6),ru(.10,.36),ru(.16,.5),ru(.10,.36),ru(-.9,.9),ru(-.9,.9))}
const pit=new THREE.Mesh(MG([[-27,-2.6,2.2],[-24.6,-1.2,1.3],[-29.5,-3.8,1.1]].map(([x,z,r])=>Sph(r,x,.2,z,1.2,.13,1,18,8))),new THREE.MeshStandardMaterial({color:0x070505,roughness:.08}));inn.add(pit);
const coal=inst(rockG,new THREE.MeshStandardMaterial({color:0x140c0a,roughness:.9,emissive:0xff3c08,emissiveIntensity:1.6}),50,inn);for(let i=0;i<50;i++){const a=ru(0,6.28),r=Math.sqrt(rnd())*2.6;put(coal,i,-52+Math.cos(a)*r,2.6+ru(0,.7),Math.sin(a)*r,ru(0,6),ru(.3,.6),ru(.3,.6),ru(.3,.6))}
const braz=new THREE.Mesh(MG([Cy(3.3,2.3,1.6,16,-52,1.6,0),...[0,1,2].map(i=>B(.4,2,.4,-52+2*Math.cos(i*2.1),0,2*Math.sin(i*2.1)))]),new THREE.MeshStandardMaterial({color:0x3a2c22,metalness:.7,roughness:.5}));inn.add(braz);const lanB=new THREE.Mesh(MG([Cy(.8,.8,.25,8),Cy(.8,.5,.4,8,0,2.1,0),...[0,1,2,3].map(i=>B(.12,2,.12,.65*Math.cos(i*1.57+.78),.1,.65*Math.sin(i*1.57+.78)))]),new THREE.MeshStandardMaterial({color:0x4a3a28,metalness:.8,roughness:.4})),lanF=new THREE.Mesh(Sph(.42,0,1,0,1,1.5,1),new THREE.MeshBasicMaterial({color:0xffffff}));inn.add(lanB,lanF);const iR=new Crowd(22,0,inn),iP=new Crowd(2,1,inn);
inn.traverse(o=>{if(o.isMesh&&o!==tube&&o!==lanF){o.castShadow=true;o.receiveShadow=true}});lanB.castShadow=false;
// ---------- light, sky
const lan=new THREE.PointLight(0xffbf88,0,130,1.5);lan.castShadow=true;lan.shadow.mapSize.set(512,512);lan.shadow.camera.near=.6;lan.shadow.camera.far=130;lan.shadow.bias=-.004;scene.add(lan);
const sun=new THREE.DirectionalLight(0xffffff,3);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0008;sun.shadow.normalBias=1.2;scene.add(sun,sun.target);const hemi=new THREE.HemisphereLight(0xffffff,0x886644,1);scene.add(hemi);const fire=new THREE.PointLight(0xff9448,0,420,1.4);scene.add(fire);const bolt=new THREE.DirectionalLight(0xaec4ff,0);bolt.position.set(-300,500,-200);scene.add(bolt);
const NG=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .5*vn(p)+.25*vn(p*2.03)+.125*vn(p*4.1)+.0625*vn(p*8.2);}`;
const SKU={top:{value:new THREE.Color()},hor:{value:new THREE.Color()},sd:{value:new THREE.Vector3()},sc:{value:new THREE.Color()},cl:{value:0},t:{value:0},fl:{value:0}};
const sky=new THREE.Mesh(new THREE.SphereGeometry(7000,32,20),new THREE.ShaderMaterial({side:1,depthWrite:false,uniforms:SKU,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:NG+`varying vec3 d;uniform vec3 top,hor,sd,sc;uniform float cl,t,fl;void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(hor,top,pow(smoothstep(0.,.55,y),.6));float s=max(dot(v,sd),0.);c+=sc*(pow(s,8.)*.16+pow(s,90.)*.5)*(1.-cl*.75);c+=sc*smoothstep(.9992,.9996,s)*14.*(1.-cl);
 vec2 u=v.xz/(y+.12);float n=fbm(vec3(u*1.1+t*.02,t*.015)),k=smoothstep(.62-cl*.42,.78-cl*.2,n)*smoothstep(0.,.1,y);vec3 cc=mix(hor*.75+sc*.10*pow(s,3.),top*.35+hor*.18,smoothstep(.4,.75,n)*cl);c=mix(c,cc,k*(.45+.5*cl));c+=fl*vec3(.7,.8,1.2)*(.3+n);gl_FragColor=vec4(c,1.);}`}));sky.frustumCulled=false;scene.add(sky);
// ---------- planar-reflection water
const RW=Math.round(W/2),RH=Math.round(H/2),HF={type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter};
const refl=new THREE.WebGLRenderTarget(RW,RH,HF),vcam=new THREE.PerspectiveCamera(),texM=new THREE.Matrix4();
const WU={tR:{value:refl.texture},tH:{value:ht},tM:{value:texM},t:{value:0},sd:SKU.sd,sc:SKU.sc,deep:{value:new THREE.Color()},shal:{value:new THREE.Color()},rain:{value:0},chop:{value:0},amb:{value:1},fl:SKU.fl};
const water=new THREE.Mesh(new THREE.PlaneGeometry(14000,14000).rotateX(-Math.PI/2),new THREE.ShaderMaterial({uniforms:WU,vertexShader:'varying vec3 w;varying vec4 q;uniform mat4 tM;void main(){w=(modelMatrix*vec4(position,1.)).xyz;q=tM*vec4(w,1.);gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}',fragmentShader:NG+`varying vec3 w;varying vec4 q;uniform sampler2D tR,tH;uniform float t,rain,chop,amb,fl;uniform vec3 sd,sc,deep,shal;
 float ht(vec2 p){float a=vn(vec3(p*.045+vec2(t*.35,t*.12),t*.25))*1.5+vn(vec3(p*.11-vec2(t*.4,-t*.3),t*.5))*.7+vn(vec3(p*.27+vec2(-t*.5,t*.6),t*.9))*.28;return a*(1.+chop*2.2);}
 float rip(vec2 p,float k){vec2 i=floor(p),f=fract(p)-.5;float h=h3(vec3(i,k)),a=fract(t*1.5+h*7.);vec2 o=(vec2(h3(vec3(i,3.+k)),h3(vec3(i,5.+k)))-.5)*.5;float r=length(f-o);return sin((r-a*.4)*60.)*smoothstep(.06,0.,abs(r-a*.4))*(1.-a);}
 void main(){vec3 V=cameraPosition-w;float D=length(V);V/=D;float e=.6+D*.0025,h=ht(w.xz);vec2 g=vec2(ht(w.xz+vec2(e,0.))-h,ht(w.xz+vec2(0.,e))-h)/e;g*=1./(1.+D*.0011);
 if(rain>0.){vec2 r=w.xz*.16;float a=rip(r,1.)+rip(r*1.7+3.,2.);g+=a*rain*.5*smoothstep(900.,150.,D);}
 vec3 N=normalize(vec3(-g.x*.55,1.,-g.y*.55));vec2 uv=q.xy/q.w+N.xz*vec2(.055,.13);vec3 rf=texture2D(tR,clamp(uv,.002,.998)).rgb;
 float F=.03+.97*pow(1.-max(dot(N,V),0.),5.);F=clamp(F*1.25+.05,0.,1.);
 vec2 hu=(w.xz-vec2(${HX0}.,${HY0}.))/vec2(${HX1-HX0}.,${HY1-HY0}.);float b=-26.;if(hu.x>0.&&hu.x<1.&&hu.y>0.&&hu.y<1.)b=texture2D(tH,hu).r;else b=-8.;
 float dp=max(-b,0.);vec3 body=mix(shal,deep,1.-exp(-dp*.16))*amb;body+=shal*max(h-.9,0.)*.025*amb;
 vec3 c=mix(body,rf,F);vec3 Hv=normalize(V+sd);c+=sc*pow(max(dot(N,Hv),0.),420.)*4.5*(1.-rain*.9);
 float fo=smoothstep(4.2,.2,dp+sin(t*1.3+w.x*.05+w.z*.06)*.8)*smoothstep(.42,.62,vn(vec3(w.xz*.22,t*.55))+.22*smoothstep(1.6,0.,dp));fo+=chop*smoothstep(1.72,2.2,h/(1.+chop*2.2)+.35*vn(vec3(w.xz*.35,t))-.1)*smoothstep(.35,.75,fbm(vec3(w.xz*.5,t*.6)))*.7;
 c=mix(c,vec3(.85,.92,.92)*amb*1.15,clamp(fo,0.,1.)*.8);c+=fl*vec3(.10,.13,.2);gl_FragColor=vec4(c,1.);}`}));water.frustumCulled=false;scene.add(water);
// ---------- rain
const RN=9000,rg=new THREE.InstancedBufferGeometry();rg.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,0,0,1,0,0,1,1,0,-1,0,0,1,1,0,-1,1,0]),3));{const a=new Float32Array(RN*4);for(let i=0;i<RN*4;i++)a[i]=rnd();rg.setAttribute('s',new THREE.InstancedBufferAttribute(a,4))}rg.instanceCount=RN;
const RU={t:{value:0},a:{value:0},cp:{value:new THREE.Vector3()}};const rain=new THREE.Mesh(rg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:2,uniforms:RU,vertexShader:`attribute vec4 s;uniform float t;uniform vec3 cp;varying float a_;varying vec2 u_;void main(){vec3 bx=vec3(420.,260.,420.);vec3 p=s.xyz*bx;p.y-=t*(210.+s.w*70.);p.x+=t*46.;p=mod(p-cp,bx)-bx*.5+cp;vec3 d=normalize(vec3(-.2,1.,.0));vec3 v=normalize(cameraPosition-p),r=normalize(cross(d,v));float D=length(cameraPosition-p);p+=d*position.y*(6.5+s.w*4.)+r*position.x*(.035+D*.00042);a_=smoothstep(8.,40.,D)*smoothstep(330.,120.,D)*(.35+.65*s.w);u_=position.xy;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,fragmentShader:'uniform float a;varying float a_;varying vec2 u_;void main(){gl_FragColor=vec4(vec3(.62,.72,.86),a*a_*.5*(1.-abs(u_.x))*sin(u_.y*3.14));}'}));rain.frustumCulled=false;scene.add(rain);
// ---------- soft sprites (dust, smoke, fire, torches, embers)
function sprites(n,add){const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,-1,0,1,1,0,-1,1,0]),3));const p=new THREE.InstancedBufferAttribute(new Float32Array(n*4),4),c=new THREE.InstancedBufferAttribute(new Float32Array(n*4),4);g.setAttribute('p',p);g.setAttribute('c',c);const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending,uniforms:{},vertexShader:'attribute vec4 p,c;varying vec4 k;varying vec2 u;varying float s;void main(){k=c;u=position.xy;s=p.x+p.z;vec4 v=viewMatrix*vec4(p.xyz,1.);v.xy+=position.xy*p.w;gl_Position=projectionMatrix*v;}',fragmentShader:NG+`varying vec4 k;varying vec2 u;varying float s;void main(){float r=length(u);float a=smoothstep(1.,${add?'0.':'.15'},r);${add?'a*=a;':'a*=smoothstep(.12,.62,fbm(vec3(u*1.7+s,s*.3))+.28*(1.-r));'}gl_FragColor=vec4(k.rgb,k.a*a);}`}));m.frustumCulled=false;scene.add(m);let i=0;return{m,begin(){i=0},add(x,y,z,r,cr,cg,cb,a){if(i<n&&a>.003){p.setXYZW(i,x,y,z,r);c.setXYZW(i,cr,cg,cb,a);i++}},end(){g.instanceCount=i;m.visible=i>0;p.needsUpdate=c.needsUpdate=true}}}
const smoke=sprites(700,false),glow=sprites(900,true);
// ---------- post: volumetric fog, bloom, grade
const cam=new THREE.PerspectiveCamera(32,W/H,4,9000);
const rt=new THREE.WebGLRenderTarget(W,H,{...HF,samples:4});rt.depthTexture=new THREE.DepthTexture(W,H,THREE.UnsignedIntType);
const FW=Math.round(W/4),FH=Math.round(H/4),frt=new THREE.WebGLRenderTarget(FW,FH,HF),frt2=new THREE.WebGLRenderTarget(FW,FH,HF),hdr=new THREE.WebGLRenderTarget(W,H,HF);const BL=[];for(let i=1;i<=6;i++)BL.push([new THREE.WebGLRenderTarget(W>>i,H>>i,HF),new THREE.WebGLRenderTarget(W>>i,H>>i,HF)]);
const qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),qm=new THREE.Mesh(new THREE.PlaneGeometry(2,2));qs.add(qm);const VS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';const pass=(m,t)=>{qm.material=m;R.setRenderTarget(t);R.render(qs,qc)};const SM=(u,f)=>new THREE.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:f,depthTest:false,depthWrite:false});
const FU={tD:{value:rt.depthTexture},iv:{value:new THREE.Matrix4()},cp:{value:new THREE.Vector3()},sm:{value:null},sM:{value:new THREE.Matrix4()},sd:SKU.sd,sc:SKU.sc,fc:{value:new THREE.Color()},dn:{value:0},hz:{value:0},fh:{value:60},fb:{value:0},t:{value:0},fp:{value:new THREE.Vector3()},fi:{value:0},fl:SKU.fl,cv:{value:1}};
const fogM=SM(FU,NG+`
#include <packing>
varying vec2 v;uniform sampler2D tD,sm;uniform mat4 iv,sM;uniform vec3 cp,sd,sc,fc,fp;uniform float dn,hz,fh,fb,t,fi,fl,cv;void main(){float d=texture2D(tD,v).r;vec4 q=iv*vec4(vec3(v,d)*2.-1.,1.);vec3 P=q.xyz/q.w,r=P-cp;float L=length(r);r/=L;float mx=min(L,4200.);
 // march only inside the layer
 float yt=fb+fh*3.2,t0=0.,t1=mx;if(r.y<-.0005){if(cp.y>yt)t0=(yt-cp.y)/r.y;}else if(r.y>.0005&&cp.y<yt)t1=min(t1,(yt-cp.y)/r.y);else if(cp.y>yt)t1=0.;
 float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),tr=1.;vec3 s=vec3(0.);const int N=26;float st=max(t1-t0,0.)/float(N);float g=max(dot(r,sd),0.);float ph=.35+1.9*pow(g,7.);
 if(t1>t0)for(int i=0;i<N;i++){float a=t0+(float(i)+j)*st;vec3 p=cp+r*a;float n=fbm(p*vec3(.0085,.016,.0085)+vec3(t*.10,-t*.03,t*.06));float de=dn*exp(-max(p.y-fb,0.)/fh)*smoothstep(.36,.60,n+cv);
  vec4 h=sM*vec4(p,1.);float li=1.;if(h.x>0.&&h.x<1.&&h.y>0.&&h.y<1.&&h.z<1.)li=step(h.z-.003,unpackRGBAToDepth(texture2D(sm,h.xy)));
  vec3 e=fc*(1.+fl*5.)+sc*ph*li*.42;float fd=length(p-fp);e+=fi*vec3(1.,.36,.08)*exp(-fd*fd/9000.);float x=exp(-de*st);s+=tr*(1.-x)*e;tr*=x;}
 float hzx=exp(-hz*min(L,9000.)*.001*(d>=1.?.35:1.));s=s+tr*(1.-hzx)*(fc*1.05+sc*.13*pow(g,5.));tr*=hzx;gl_FragColor=vec4(s,tr);}`);
const blM=SM({a:{value:null},d:{value:new THREE.Vector2()}},'varying vec2 v;uniform sampler2D a;uniform vec2 d;void main(){vec4 c=texture2D(a,v)*.227;c+=(texture2D(a,v+d*1.385)+texture2D(a,v-d*1.385))*.316;c+=(texture2D(a,v+d*3.23)+texture2D(a,v-d*3.23))*.0703;gl_FragColor=c;}');
const mxM=SM({a:{value:rt.texture},f:{value:frt.texture}},'varying vec2 v;uniform sampler2D a,f;void main(){vec4 g=texture2D(f,v);gl_FragColor=vec4(min(texture2D(a,v).rgb,vec3(40.))*g.a+g.rgb,1.);}');
const brM=SM({a:{value:hdr.texture}},'varying vec2 v;uniform sampler2D a;void main(){vec3 c=texture2D(a,v).rgb;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.85,1.9,l),1.);}');
const GU={a:{value:hdr.texture},ex:{value:1},sh:{value:new THREE.Color()},hi:{value:new THREE.Color()},sa:{value:1},co:{value:1},bl:{value:1},t:{value:0}};BL.forEach((b,i)=>GU['b'+i]={value:b[0].texture});
const grM=SM(GU,`varying vec2 v;uniform sampler2D a,b0,b1,b2,b3,b4,b5;uniform float ex,sa,co,bl,t;uniform vec3 sh,hi;vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec3 c=texture2D(a,v).rgb;c+=bl*(texture2D(b0,v).rgb*.30+texture2D(b1,v).rgb*.26+texture2D(b2,v).rgb*.22+texture2D(b3,v).rgb*.18+texture2D(b4,v).rgb*.14+texture2D(b5,v).rgb*.10);c*=ex;c=aces(c*.8);c=pow(c,vec3(1./2.2));float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,sa);c=mix(vec3(.45),c,co);c+=sh*(1.-smoothstep(0.,.55,l))+hi*smoothstep(.4,1.,l);vec2 q=v-.5;c*=1.-.34*smoothstep(.12,.75,dot(q,q)*1.35);c+=(fract(sin(dot(v*vec2(1920.,1080.)+t*61.,vec2(12.9898,78.233)))*43758.5)-.5)*.016;gl_FragColor=vec4(c,1.);}`);
const pm_=new THREE.PMREMGenerator(R),es=new THREE.Scene(),esk=sky.clone();es.add(esk);let env=null,fc=0;
// ---------- small set: water ripples in a bowl
const bw=new THREE.Group();scene.add(bw);{const pr=[[.2,0],[3,.2],[5.6,2],[6.4,4.2],[6,4.3],[5.2,2.4],[2.8,.8],[.1,.7]].map(p=>new THREE.Vector2(...p));const b=new THREE.Mesh(new THREE.LatheGeometry(pr,48),new THREE.MeshStandardMaterial({color:0xa86f3e,roughness:.6,side:2}));const f=new THREE.Mesh(B(120,2,120,0,-2,0),M.brick);const w=new THREE.Mesh(new THREE.CircleGeometry(5.7,64,0,TAU),new THREE.MeshStandardMaterial({color:0x16343a,roughness:.04,metalness:.3}));const g=new THREE.RingGeometry(0,5.75,72,44).rotateX(-Math.PI/2);w.geometry=g;w.position.y=3.4;bw.w=w;bw.add(b,f,w);bw.traverse(o=>{o.castShadow=o.receiveShadow=true});w.castShadow=false}
// ---------- looks: az el sun power top hor amb fogcol dens haze fogH clouds exposure lamps shadowTint lightTint sat con cover env
const LO=(az,el,sc,si,top,hor,am,fc,dn,hz,fh,cl_,ex,la,sh,hi,sa,co,cv)=>({az,el,sc:C(sc),si,top:C(top),hor:C(hor),am,fc:C(fc),dn,hz,fh,cl:cl_,ex,la,sh:V(...sh),hi:V(...hi),sa,co,cv});
const LOOK={
 dawn:LO(25,14,'#ffcf9c',4.1,'#2c62aa','#dcae94',.68,'#8f8494',.0026,.045,14,.4,.93,.5,[-.014,.004,.034],[.018,.008,-.006],.98,1.18,.02),
 day:LO(120,38,'#fff0d8',3.7,'#4b86c4','#cfd6d6',.95,'#b8b4a8',.0008,.09,20,.25,.95,.05,[-.008,.003,.02],[.018,.008,-.01],1.08,1.07,0),
 dust:LO(165,13,'#ffc48e',4.0,'#486896','#c99c7c',.66,'#907a70',.0036,.11,20,.6,.95,1,[-.01,.004,.026],[.018,.008,-.006],.92,1.20,.03),
 cutday:LO(52,30,'#ffd9a8',3.3,'#3f78b8','#d8bf9c',.68,'#b8a890',0,.10,20,.45,1.0,.1,[-.008,.003,.02],[.018,.008,-.01],1.1,1.08,0),
 plan:LO(62,42,'#a8c4e8',1.5,'#26354f','#5c708c',.8,'#50627c',0,.10,20,.2,1.1,.2,[-.02,.0,.04],[.02,.01,0],.62,1.12,0),
 night:LO(60,34,'#8fa8d8',1.25,'#0b1226','#26345a',.62,'#1c2744',0,.12,30,.4,1.3,1.3,[-.014,.002,.036],[.02,.008,-.006],1.05,1.12,0),
 enight:LO(150,30,'#8fa8d8',1.3,'#0a1122','#243252',.62,'#1b2540',.0012,.12,24,.5,1.35,1.3,[-.014,.002,.036],[.026,.01,-.012],1.06,1.12,.03),
 storm:LO(170,16,'#f0bd8c',2.6,'#7f7668','#c9a27c',.95,'#a88762',.0034,.26,40,.7,1.0,0,[-.006,.002,.014],[.02,.01,-.008],.86,1.02,.2),
 room:LO(70,52,'#ffd6a0',2.5,'#5f8ec0','#c8b498',.55,'#a89880',0,.0,20,.2,1.05,0,[-.01,.002,.024],[.024,.01,-.014],1.14,1.08,0),
 cave:LO(60,30,'#000000',0,'#000000','#000000',.05,'#050403',0,0,20,0,1.45,1,[-.01,.0,.018],[.024,.01,-.014],1.08,1.12,0),
 after:LO(205,24,'#ffdcae',3.7,'#5f86ae','#c9b496',.6,'#b0a08c',.0010,.16,20,.3,.98,0,[-.01,.002,.02],[.016,.008,-.006],.86,1.16,0)};
const A=i=>T[i].a,Z=i=>i+1<T.length?T[i+1].a:T[i].b+1.6,DUR=T[52].b+2.2;
// state shared by the sets, filled by each shot
const ST={};const rr=(i,k)=>{const x=Math.sin(i*12.9898+k*78.233)*43758.5453;return x-Math.floor(x)};const W0={lx:0,ly:6,lz:0,li:0,a:1,b:1,c:1,e:1,g:1,sk:0,gl:0,pr:1,fire:0,smk:0,tor:1,pile:0,sgl:0,inR:0,inP:0,csm:0,fill:0,dig:0,crew:0,army:0,ax:0,ramp:0,rc:0,old:1,pit:0,lamp:1,fires:0,gatef:0,diggers:0,rom:0,fade:0,mound:1,drop:0,coals:0,three:0,seep:0};
const lnS=(t,a,b)=>ss(a,b,t),SH=[];
const shot=(t0,set,lk,p0,q0,p1,q1,f=33,fn=null,o={})=>SH.push({t0,set,lk,p0,q0,p1,q1,f,fn,...o});
shot(0,'cut','night',[-60,86,250],[0,40,-30],[-26,-19,62],[-8,-22,-10],36,(s,t,u)=>{s.li=.9;s.lx=14;s.ly=-20;s.lz=-6;s.fade=ss(2.75,3.1,t)});
shot(A(1),'inn','cave',[-24,8.6,1.5],[10,6,0],[17,8.2,2.4],[42,2.5,0],40,(s,t,u)=>{s.li=1.25*ss(0,.12,u);s.lx=lp(-8,33,ss(0,.9,u));s.ly=7.6+Math.sin(t*2)*.4;s.lz=-1.5});
shot(A(2),'inn','cave',[7.5,3.6,4.6],[15,.4,0],[10,2.7,3.6],[15.3,.4,0],34,s=>{s.li=.6;s.lx=19;s.ly=4.4;s.lz=-2.8});
shot(A(3),'inn','cave',[4,7.2,-1.5],[-10,2,1],[-5.5,4.6,-1.6],[-14,.9,2],38,(s,t,u)=>{s.li=.7;s.lx=lp(6,-9,ss(0,.5,u));s.ly=4.8;s.lz=-3});
shot(A(4),'inn','cave',[-66,8,0],[30,5.5,0],[-74,8,0],[30,5.5,0],36,(s,t,u)=>{s.li=1.5*(1-ss(.72,.93,u));s.lx=20;s.ly=6;s.lz=0});
shot(A(5),'inn','cave',[-66,8,0],[30,5.5,0],[-60,7.6,0],[30,5.5,0],36,(s,t,u)=>{s.spark=1;s.fade=ss(.88,.99,u)});
shot(A(6),'ext','dawn',[1080,34,360],[560,70,20],[1010,360,560],[270,84,0],34,(s,t,u)=>{s.fade=1-ss(0,.07,u);s.lamp=1});
shot(A(7),'ext','dawn',[1000,380,560],[260,84,0],[430,560,820],[230,80,0],34);
shot(A(8),'ext','dawn',[-300,250,470],[60,92,40],[-430,168,250],[10,100,-10],34);
shot(A(9),'ext','dust',[-760,150,250],[-350,96,-40],[-640,122,170],[-250,102,-10],33,(s,t,u)=>{s.army=1;s.ax=lp(-300,0,u)});
shot(A(10),'room','room',[34,40,66],[-6,14,-30],[22,36,56],[-10,14,-34],42,(s,t,u)=>{s.crew=1;s.fill=lp(.02,.26,u)});
shot(A(11),'room','room',[10,38,40],[-18,24,-46],[4,47,34],[-14,41,-46],42,(s,t,u)=>{s.fill=lp(.26,.74,ss(.05,.95,u));s.fade=ss(.86,.99,u)});
shot(A(12),'cut','cutday',[10,52,262],[14,8,-20],[26,44,226],[18,10,-20],36,(s,t,u)=>{s.a=s.b=s.c=0;s.pr=0;s.g=ss(.02,.3,u);s.e=ss(.32,.62,u)});
shot(A(13),'cut','cutday',[26,44,226],[18,10,-20],[30,38,190],[20,14,-20],36,s=>{s.a=s.b=s.c=0;s.pr=0});
shot(A(14),'ext','dust',[-238,112,58],[0,118,0],[-232,106,54],[-196,84,34],36,(s,t,u)=>{s.army=2},{e:[.45,.85]});
shot(A(15),'cut','cutday',[-190,-14,205],[-168,-24,0],[-96,-22,190],[-86,-34,0],36,(s,t,u)=>{s.a=lp(.12,.62,u);s.b=s.c=0;s.pr=0;s.diggers=1});
shot(A(16),'cut','plan',[-60,16,260],[-6,-8,0],[-36,14,236],[2,-6,0],36,(s,t,u)=>{s.a=lp(.62,1,ss(0,.22,u));s.b=s.c=0;s.pr=ss(.26,.42,u);s.gl=.7*ss(.02,.1,u);s.fire=ss(.55,.66,u)*(1-ss(.94,.98,u));const k=ss(.70,.88,u)*(1-ss(.94,.99,u));s.sk=k*4.5;s.tilt=k*.16});
shot(A(17),'bw','night',[14,15,15],[0,3,0],[10,12,11],[0,3.2,0],34,s=>{s.li=.55;s.lx=-9;s.ly=9;s.lz=-5});
shot(A(18),'cut','cutday',[96,16,220],[66,-12,0],[24,-4,196],[8,-24,0],36,(s,t,u)=>{s.b=ss(.02,.8,u);s.c=0;s.diggers=2});
shot(A(19),'inn','cave',[-34,8.4,2.4],[10,6,0],[-28,8,-1.6],[12,6,0],38,(s,t,u)=>{s.inR=1;s.li=1.1;s.lx=-14;s.ly=10;s.lz=0});
shot(A(20),'inn','cave',[-60,8.6,0],[10,6,0],[-56,8.4,0],[14,6,0],38,(s,t,u)=>{s.inR=2;s.li=1.2*(1-ss(.5,1,u));s.lx=-22+u*40;s.ly=9});
shot(A(21),'inn','cave',[-60,8.6,0],[14,6,0],[-58,8.4,0],[14,6,0],38,(s,t,u)=>{s.inR=2;s.li=.35*(1-ss(0,.7,u));s.lx=20;s.ly=9;s.fade=ss(.35,.8,u)});
shot(A(22),'inn','cave',[-20,9,0],[40,3,0],[-14,8.6,0],[40,3,0],40,(s,t,u)=>{s.li=1;s.lx=18;s.ly=9;s.fade=0});
shot(A(23),'inn','cave',[8,9.4,3.6],[40,3,0],[20,8.2,-3.4],[41,3.4,0],40,(s,t,u)=>{s.li=.9;s.lx=22;s.ly=9.5;s.sgl=ss(.55,.75,u)});
shot(A(24),'inn','cave',[20,8.2,-3.4],[41,3.4,0],[23,7,-1.5],[41,3.6,0],40,(s,t,u)=>{s.li=.5;s.lx=24;s.ly=10;s.sgl=1});
shot(A(25),'inn','cave',[23,7,-1.5],[41,3.6,0],[2,8.4,0],[41,3.6,0],40,(s,t,u)=>{s.li=.5*(1-ss(.6,1,u));s.lx=24;s.ly=10;s.sgl=1-ss(.7,1,u)});
shot(A(26),'inn','cave',[6,9.2,3],[-8,.5,0],[-14,8.8,3],[-28,.4,0],38,(s,t,u)=>{s.li=.95;s.lx=lp(-2,-22,u);s.ly=6.2;s.lz=-2.6});
shot(A(27),'inn','cave',[-20,4.4,4.6],[-27.2,.2,-2.6],[-22,3.8,3.4],[-27.2,.2,-2.6],32,s=>{s.li=.75;s.lx=-32;s.ly=5;s.lz=-4});
shot(A(27)+4.1,'inn','cave',[-27.5,3.4,6.6],[-34,.5,1.5],[-29.5,2.5,5.4],[-34,.6,1.5],30,s=>{s.li=.55;s.lx=-25.5;s.ly=6.2;s.lz=5.5});
shot(A(28),'inn','cave',[-42,7.6,5.4],[-52,3.2,0],[-44.5,6.4,4.2],[-52,5,0],36,(s,t,u)=>{s.li=.25;s.lx=-40;s.ly=9;s.lz=-3;s.coals=1;s.drop=u/.13;s.csm=ss(.13,.5,u)});
shot(A(29),'cut','night',[-20,6,236],[6,-20,0],[-14,0,214],[6,-22,0],36,s=>{s.li=0;s.rom=1;s.tor=1});
shot(A(30),'cut','night',[-14,-4,190],[2,-26,0],[22,0,200],[30,-14,0],36,(s,t,u)=>{s.rom=1;s.smk=ss(.02,.2,u);s.smu=u*1.25;s.tor=1});
shot(A(31),'cut','night',[30,8,236],[16,-18,0],[-12,-14,132],[-14,-30,0],36,(s,t,u)=>{s.smk=1-ss(.1,.35,u);s.smu=1.3;s.tor=0;s.pile=1;s.li=.8*ss(.35,.6,u);s.lx=-24;s.ly=-17;s.lz=-9;s.gl=.55*ss(.62,.8,u);s.lone=1});
shot(A(32),'cut','night',[-62,-22,104],[-24,-32,-6],[-48,-26,92],[-20,-28,-6],36,(s,t,u)=>{s.pile=ss(.38,.86,u);s.crewP=1;s.li=1;s.lx=-44;s.ly=-34;s.lz=-9;s.rom=0});
shot(A(33),'inn','cave',[-70,8.6,2],[-20,6,0],[-62,8,1.2],[-20,5,0],38,(s,t,u)=>{s.inP=1;s.li=1.1*(1-ss(.62,.96,u));s.lx=-24.5;s.ly=9.4;s.lz=1.4;s.csm=.62*ss(.3,.9,u);s.seep=1});
shot(A(34),'cut','night',[-40,-18,170],[4,-40,0],[-14,-26,120],[8,-40,0],36,(s,t,u)=>{s.b=1;s.fire=ss(.55,.95,u);s.pile=1;s.li=.6;s.lx=-30;s.ly=-42;s.lz=-9;s.crewP=2*(u<.5)});
shot(A(35),'cut','night',[-30,20,250],[4,10,-20],[-26,24,238],[4,14,-20],36,(s,t,u)=>{s.fire=1;s.pile=1;s.sk=lp(0,2.4,u*u);s.shk=.5});
shot(A(36),'cut','night',[-26,24,238],[4,14,-20],[-22,26,226],[4,16,-20],36,(s,t,u)=>{s.pile=1;s.sk=lp(2.4,6,ss(0,.46,u));s.fire=1-ss(.4,.9,u);s.shk=1-ss(.42,.52,u);s.dst=1});
shot(A(37),'cut','cutday',[-60,34,240],[4,22,-20],[-48,34,214],[4,24,-20],36,(s,t,u)=>{s.pile=1;s.sk=6;s.dst=(1-ss(.1,.8,u));s.fade=1-ss(0,.12,u)});
shot(A(38),'cut','cutday',[-48,34,214],[4,24,-20],[34,34,176],[20,16,-20],36,(s,t,u)=>{s.pile=1;s.sk=6;s.press=ss(.05,.2,u)});
shot(A(39),'ext','dust',[-215,196,390],[-42,98,250],[-190,170,370],[-34,100,250],34,(s,t,u)=>{s.army=3;s.ramp=ss(.02,.5,u);s.rc=ss(.70,.92,u)});
shot(A(40),'ext','enight',[-235,132,96],[0,106,0],[-205,124,76],[0,108,0],34,(s,t,u)=>{s.army=4;s.gatef=1-ss(.75,1,u)*.6});
shot(A(41),'ext','enight',[-470,330,64],[10,84,48],[-430,305,60],[10,84,48],36,(s,t,u)=>{s.three=u;s.ramp=1;s.rc=1});
shot(A(42),'ext','enight',[-60,330,470],[230,90,20],[-40,320,460],[235,90,20],36,(s,t,u)=>{s.lamp=1-ss(.1,.75,u);s.ramp=1;s.rc=1});
shot(A(43),'ext','enight',[80,190,350],[230,92,30],[330,170,330],[330,94,-20],36,(s,t,u)=>{s.lamp=.0;s.fires=u;s.ramp=1;s.rc=1});
shot(A(44),'ext','after',[330,180,420],[240,94,0],[250,200,470],[210,92,0],35,(s,t,u)=>{s.lamp=0;s.old=lp(1,.72,u)},{});
shot(A(45),'ext','storm',[-190,190,430],[120,92,40],[-240,210,400],[100,92,30],35,(s,t,u)=>{s.lamp=0;s.old=lp(.72,.10,ss(0,.9,u))});
shot(A(46),'cut','cutday',[60,34,190],[40,16,-20],[52,34,180],[40,16,-20],36,(s,t,u)=>{s.sk=6;s.azr=u*560;s.pile=1});
shot(A(47),'room','room',[18,48,46],[-6,34,-30],[4,42,20],[-10,34,-46],40,(s,t,u)=>{s.fill=.86;s.dig=ss(.18,.95,u);s.crew=2});
shot(A(48),'room','room',[-46,34,34],[-40,30,-46],[34,33,32],[30,30,-46],40,(s,t,u)=>{s.fill=lp(.7,.02,ss(0,.6,u));s.dig=1});
shot(A(48)+6.35,'inn','cave',[10,8.6,3],[41,3,0],[18,8,2],[41,3,0],40,s=>{s.li=1.2;s.lx=24;s.ly=8.6});
shot(A(48)+7.3,'cut','cutday',[-20,-14,190],[-6,-26,0],[-10,-8,204],[0,-22,0],36,s=>{s.sk=6;s.pile=1});
shot(A(49),'cut','cutday',[-10,-8,204],[0,-22,0],[24,26,292],[20,-6,-20],36,(s,t,u)=>{s.sk=6;s.pile=1;s.gl=.35*ss(.4,.7,u)});
shot(A(50),'ext','after',[-160,330,430],[170,88,20],[120,560,420],[250,88,0],35,(s,t,u)=>{s.lamp=0;s.old=.10;s.pit=Math.round(ss(.12,.72,u)*20)/20});
shot(A(51),'inn','cave',[-6,8.4,2],[41,3,0],[12,8,1.4],[41,3,0],40,s=>{s.li=1;s.lx=26;s.ly=8;s.lz=-2});
shot(A(52),'inn','cave',[12,8,1.4],[41,3,0],[2,8.2,.8],[41,3,0],40,(s,t,u)=>{s.li=1.15*(1-ss(.66,.76,u));s.lx=26;s.ly=8;s.lz=-2;s.fade=ss(.86,.98,u)});
window.META={DUR,shots:SH.map(s=>s.t0)};
const pline=(P,k)=>{const L=[];let S=0;for(let i=1;i<P.length;i++){const l=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);L.push(l);S+=l}let d=cl(k)*S;for(let i=0;i<L.length;i++){if(d<=L[i]||i==L.length-1){const u=Math.min(1,d/L[i]);return[lp(P[i][0],P[i+1][0],u),lp(P[i][1],P[i+1][1],u)]}d-=L[i]}};
const dust=(x,y,z,r,a,c)=>smoke.add(x,y,z,r,c[0],c[1],c[2],a),flick=(t,i)=>.82+.18*Math.sin(t*19+i*5)*Math.sin(t*13+i*3);
const torch=(x,y,z,e,s=1)=>{glow.add(x,y,z,1.5*s,8,3.3,.85,e);glow.add(x,y-.6,z,10*s,1,.36,.08,.32*e)};
const flame=(t,x,y,z,s,e,n=9)=>{for(let i=0;i<n;i++){const h=hash(i,Math.round(x*3+z)),k=(t*(1.1+h*.6)+h)%1;glow.add(x+(h-.5)*s*1.3+Math.sin(t*5+i)*s*.15,y+k*s*3,z+(hash(i+5,Math.round(z))-.5)*s*1.2,(s*.8-.5*s*k),1.5,.46*(1-k*.6),.07,e*(1-k)*.42)}};
function exterior(s,t,l){setLand(s.pit);const o=s.old,ruin=o<1,lf=l.la*s.lamp;
 const f=ruin?Math.max(.02,o):1;ZS.forEach((z,i)=>put(wallI,i,0,PH-1,z,0,1,z===0?.001:f*(ruin?.75+.5*hash(i,2):1),1));TZ.forEach((z,i)=>{put(twI,i,1,PH-1,z,0,1,f*(ruin?.7+.6*hash(i,8):1),1);put(twLi,i,1,PH-1,z,0,1,ruin?.001:1,1);twLi.setColorAt(i,_c.setRGB(3.2*lf,1.4*lf,.4*lf))});for(const k of[wallI,twI,twLi])k.instanceMatrix.needsUpdate=true;twLi.instanceColor.needsUpdate=true;gate.visible=!ruin;gA.scale.y=f;gA.position.set(0,PH-1,0);gate.position.set(0,PH-1,0);
 hI.forEach(k=>{k.L.forEach((h,i)=>{const e=ruin?Math.max(.001,f*(.5+hash(i,31))):1;for(const p of['w','o','l'])put(k[p],i,h.x,PH-1.5,h.z,h.r,1,h.hh*(p=='w'?e:ruin?.001:1),1);const a=h.ph<.6?lf*(.5+h.ph)*(1+.12*Math.sin(t*7+h.ph*80)):.0;k.l.setColorAt(i,_c.setRGB(3.2*a+.01,1.45*a+.008,.42*a+.006))});for(const p of['w','o','l'])k[p].instanceMatrix.needsUpdate=true;k.l.instanceColor.needsUpdate=true});tem.scale.y=ruin?Math.max(.05,o):1;
 mound.position.y=glac.position.y=PH-1;const bk=t>A(12);mound.visible=glac.visible=bk;mound.scale.y=glac.scale.y=ruin?.55+.45*o:1;
 ramp.visible=s.ramp>0;ramp.position.set(0,PH-1,250);ramp.scale.set(Math.max(.01,s.ramp),Math.max(.01,s.ramp*(1-.72*s.rc)),1);
 const lit=.3+.14*l.si,dc=[.66*lit,.53*lit,.4*lit];
 if(s.rc>0&&s.rc<1)for(let i=0;i<90;i++){const h=rr(i,4),g=rr(i,8),k=cl(s.rc*1.2-h*.2);dust(-6-g*80,PH+4+h*18+k*22,250+(rr(i,3)-.5)*50*(1+k),8+20*k,.5*(1-k)*Math.min(1,k*8),dc)}
 army.begin();gar.begin();const T1=(i,n=17)=>i%n==0;
 if(s.army==1){let i=0;for(let b=0;b<7;b++)for(let r=0;r<5;r++)for(let a=0;a<6;a++)for(let c=0;c<7;c++){const x=-440+s.ax-r*72-a*8.4+(hash(i,1)-.5)*1.6,z=-250+b*76+c*8.2+(hash(i,2)-.5)*1.6,y=gH(x,z);army.add(x,y,z,0,{t,ph:hash(i,3),walk:1,spear:1});if(T1(i))torch(x,y+15,z+2,flick(t,i));i++}for(let j=0;j<90;j++){const h=hash(j,51),k=(t*.35+h)%1;dust(-430+s.ax-h*400,PH+6+k*14,-260+hash(j,52)*560,14+26*k,.16*(1-k)*Math.min(1,k*5),dc)}}
 if(s.army==2){for(let i=0;i<70;i++){const x=-212+(i%7)*7-Math.floor(i/14)*0-(i%7)*1.5,z=60-Math.floor(i/7)*9.5+(hash(i,2)-.5)*2;if(Math.hypot(x+236,z-56)<13)continue;army.add(x,gH(x,z),z,(hash(i,5)-.5)*.3,{t,ph:hash(i,3),walk:.04,spear:1})}}
 if(s.army==3){const n=70;for(let i=0;i<n;i++){const u=(i/n+t*.05)%1,x=lp(-200,-14,u),z=250+((i%5)-2)*6,on=s.rc>.1&&x>-104,y=x>-99*s.ramp-6?PH+Math.max(0,(x+99)/92*24*s.ramp)*(1-.8*s.rc):gH(x,z);army.add(x,y,z,0,{t,ph:i*.37,walk:1,spear:i%3==0})}for(let i=0;i<24;i++)gar.add(2,PH+26,190+i*5.4,Math.PI,{t,ph:i*.3,walk:.05,spear:1})}
 if(s.army==4){for(let i=0;i<110;i++){const x=-34-(i%10)*8-hash(i,1)*5,z=(Math.floor(i/10)-5)*8.5;army.add(x,gH(x,z),z,0,{t,ph:hash(i,3),walk:.5,spear:1});if(i%9==0)torch(x,gH(x,z)+15,z,flick(t,i))}for(let i=0;i<22;i++)gar.add(2,PH+(Math.abs(i*7-74)<18?32:26),-74+i*7,Math.PI,{t,ph:i*.3,walk:.05,spear:1});for(let i=0;i<7;i++)flame(t,-9-hash(i,3)*10,PH,(i-3)*6,6,s.gatef,9);for(let i=0;i<26;i++){const h=hash(i,71),k=(t*.3+h)%1;dust(-10+k*20,PH+20+k*100,(h-.5)*34,10+26*k,.4*(1-k)*Math.min(1,k*6),[.16,.13,.13])}fire.intensity=5200*s.gatef*flick(t,1);fire.position.set(-26,PH+16,0)}
 army.end();gar.end();
 if(s.three){const P=[[-6,-150,.1],[-20,250,.4],[-14,0,.7]];P.forEach(([x,z,d],i)=>{const e=ss(d,d+.08,s.three)*(1-ss(d+.24,d+.34,s.three)*.75);flame(t,x-8,PH+4,z,20,Math.min(1,e*1.3),16);glow.add(x-8,PH+16,z,95,1.2,.42,.08,.6*e)})}
 if(s.fires){HL.forEach((h,i)=>{if(h.ph<.34){const st=(h.x/520)*.75+h.ph*.3,e=ss(st,st+.05,s.fires*1.15);if(e>0){flame(t,h.x,PH+10,h.z,6,e*.9,6);for(let j=0;j<3;j++){const q=hash(i,j),k=(t*.25+q)%1;dust(h.x+k*30,PH+26+k*80,h.z,9+24*k,.32*e*(1-k)*Math.min(1,k*6),[.2,.12,.09])}}}});fire.position.set(lp(70,400,s.fires),PH+30,10);fire.intensity=6500*ss(0,.1,s.fires)*flick(t,2)}
 if(ruin&&t<A(46)+2)for(let j=0;j<80;j++){const h=hash(j,91),k=(t*.28+h)%1;dust(-250+((h*900+t*140)%900),PH+4+hash(j,92)*34,-300+hash(j,93)*640,30+34*k,.20*Math.sin(k*3.14),dc)}
}
const PRP=[];for(let i=0;i<12;i++)PRP.push(-54+i*8);
function cutaway(s,t,l){CUU.a.value=s.a;CUU.b.value=s.b;CUU.c.value=s.c;CUU.gl.value=s.gl;CUU.sq.value=ss(0,6,s.sk)*(s.tilt?0:1);cw.position.y=-s.sk;cw.rotation.z=(s.tilt||0);cE.visible=s.e>.01;cE.scale.set(1,Math.max(.01,s.e),1);cG.visible=s.g>.01;cG.scale.set(1,Math.max(.01,s.g),1);cw.tl.material.color.setRGB(3*l.la,1.35*l.la,.4*l.la);
 const pr=s.press||0;cE.position.x=-pr*1.2*(1+Math.sin(t*2.2)*.5);cG.position.x=pr*1.2*(1+Math.sin(t*2.2)*.5);
 PRP.forEach((x,i)=>{const on=s.a>.95?s.pr*ss(i*.05,i*.05+.3,s.pr*1.0001+(s.pr>=1?1:0)):0,k=on*(1-ss(2,5,s.sk)*(Math.abs(x-6)<34?1:0));put(pI,i,x,-46,0,0,1,Math.max(.001,k),1,0,s.sk>1&&Math.abs(x-6)<34?.25*(i%2?1:-1)*ss(1,4,s.sk):0)});for(let i=PRP.length;i<30;i++){const x=-250+(i-12)*11;if(i<18&&s.a>.4)put(pI,i,x,-2-(x+265)*.55,0,0,1,1,1);else if(i<28&&s.a>.4+(i-18)*.03)put(pI,i,-178+(i-18)*12.4,-46,0);else put(pI,i,0,-900,0)}pI.instanceMatrix.needsUpdate=true;
 for(let i=0;i<12;i++){const k=(i+.5)/12,[x,y]=pline(RG,k);put(rI,i,x,s.b>k&&!(s.pile>0&&t>A(34)&&0)?y:-900,0)}rI.instanceMatrix.needsUpdate=true;
 PIL.forEach((p,i)=>{const k=cl(s.pile*1.35*26-i*1.35,0,1),d=1-k;put(pile,i,p[0]-(1-k)*4,k<=0?-900:p[1]+d*d*9,p[2],p[4],1,1,1,p[3]+d*1.6,p[5])});pile.instanceMatrix.needsUpdate=true;shM.emissiveIntensity=s.gl*.25;
 const lit=.3+.14*l.si;cP.begin();cR.begin();cTop.begin();
 if(s.diggers==1){const[x,y]=pline(PG,s.a);for(let i=0;i<9;i++){const d=i*11+7,k=Math.max(0,s.a-d/330),[px,py]=pline(PG,k);cP.add(px,py-HH+.3,-6-(i%2)*6,i%3==2?Math.PI:0,{t,ph:i*.3,walk:i<2?0:1,lean:i<2?.9+.5*Math.sin(t*6+i):.2,arm:i<2?1.6+.9*Math.sin(t*6+i):undefined,shield:0,s:1.12})}torch(x-14,y+3,-3,flick(t,1),.8);torch(x-60,y+3,-3,flick(t,2),.8);fire.position.set(x-12,y+2,-4);fire.intensity=620;for(let j=0;j<10;j++){const h=hash(j,3),k=(t*1.3+h)%1;dust(x-2-k*9,y-3+k*3,-4,1.6+4*k,.5*(1-k),[.55*lit,.42*lit,.3*lit])}}
 if(s.diggers==2){const[x,y]=pline(RG,s.b);for(let i=0;i<8;i++){const k=Math.max(0,s.b-(i*11+7)/175);if(k<=0&&i>1)continue;const[px,py]=pline(RG,k);cR.add(px,py-HH+.3,-6-(i%2)*6,Math.PI,{t,ph:i*.3,walk:i<2?0:1,lean:i<2?.9+.5*Math.sin(t*6+i):.2,arm:i<2?1.6+.9*Math.sin(t*6+i):undefined,shield:0,s:1.12})}torch(x+14,y+3,-3,flick(t,1),.8);fire.position.set(x+12,y+2,-4);fire.intensity=620;for(let i=0;i<6;i++){const x_=-60+i*15;cP.add(x_,-46-HH+.3,-8,0,{t,ph:i*.4,walk:.3,lean:.4,shield:0,s:1.12})}torch(-20,-42,-3,flick(t,5),.8)}
 if(s.rom){const n=14;for(let i=0;i<n;i++){const k=.98-i*.052,[px,py]=pline(RG,k),d=s.smk?ss(k,k-.25,1-(s.smu||0)):0,dead=s.smk?ss(.0,.1,(s.smu||0)-(1-k)*.8-.08):0;cR.add(px,py-HH+.3,-6-(i%2)*6,Math.PI,{t,ph:i*.3,walk:.12+dead*.4,lean:dead*1.1,spear:0,s:1.12});if(i%3==0)torch(px,py+4,-3,flick(t,i)*(1-dead),.8)}cP.add(-66,-46-HH+.3,-7,0,{t,walk:.05,shield:0,s:1.12});cP.add(-76,-46-HH+.3,-12,0,{t,ph:.4,walk:.05,shield:0,s:1.12});flame(t,-55,-52,-6,2.6,1,8);fire.position.set(-55,-44,0);fire.intensity=1100*flick(t,1)}
 if(s.lone)cP.add(-58,-53.3,-8,.4,{t,walk:0,lean:2.6,shield:0,s:1.0,arm:1});
 if(s.crewP){for(let i=0;i<5;i++){const x=-44+(i%2)*8-Math.floor(i/2)*11+Math.sin(t*1.6+i*2)*3*(s.crewP==1?1:0);cP.add(x,-46-HH+.3,-6-(i%3)*4.5,0,{t,ph:i*.3,walk:.5,lean:.35+.25*Math.sin(t*3+i),arm:1.7+.6*Math.sin(t*3+i),shield:0,s:1.12})}torch(-56,-42,-3,flick(t,1),.9)}
 if(s.smk>0){const P=[[-55,-48],[-38,-42],[-38,-21],[52,-21],[122,-2],[150,60]],u=s.smu||0;for(let i=0;i<190;i++){const h=hash(i,17),sp_=.22,k=(h+t*sp_)%1;if(k>u)continue;const[x,y]=pline(P,k),r=5+3.5*hash(i,5)+(k>.8?22*(k-.8)*5:0);dust(x+(hash(i,7)-.5)*7,y+(hash(i,9)-.35)*6,-4-hash(i,3)*8,r,.55*s.smk*(1-ss(.85,1,k)),[.30,.25,.08])}}
 if(s.fire>0){PRP.forEach((x,i)=>{if(Math.abs(x-6)<44){const e=ss(i*.055,i*.055+.25,s.fire*1.1);if(e>0)flame(t,x,-52,-5,3.6,e*.8,7)}});fire.position.set(6,-44,-9);fire.intensity=3200*s.fire*flick(t,1);for(let i=0;i<26;i++){const h=hash(i,33),k=(t*.35+h)%1;dust(-50+h*90-k*20,-42+k*6,-8,5+7*k,.35*s.fire*(1-k),[.12,.09,.08])}}
 if(s.dst)for(let i=0;i<80;i++){const h=rr(i,41),g=rr(i,43),k=(t*.24+rr(i,47))%1;dust((h<.5?-60:62)+(g-.5)*120,2+k*50,-10-60*rr(i,44),16+26*k,.42*s.dst*(1-k)*Math.min(1,k*6),[.62*lit+.03,.5*lit+.03,.38*lit+.03])}
 if(t>A(14)&&l.la>.9)for(let i=0;i<40;i++){const x=-120-(i%10)*22-hash(i,1)*9,z=-50-Math.floor(i/10)*34;cTop.add(x,0,z,0,{t,ph:hash(i,2),walk:.05,spear:1,s:1.12});if(i%6==0)torch(x,17,z,flick(t,i))}
 cP.end();cR.end();cTop.end()}
function interior(s,t){iS.instanceMatrix;IS.forEach((p,i)=>put(iS,i,p[0],p[1],p[2],p[4],1,1,1,p[3],p[5]));iS.instanceMatrix.needsUpdate=true;const hide=s.inR>0||s.inP>0||s.coals>0;iS.visible=hR.visible=!hide;hP.visible=!hide&&!s.coals;cry.visible=!s.inR&&!s.inP;pit.visible=!s.inR&&!s.inP;braz.visible=coal.visible=s.coals>0;shM.emissiveIntensity=s.sgl*.10;
 const lv=s.li>0&&!s.inR&&!s.inP&&!s.coals;lanB.visible=lanF.visible=lv||s.li>0&&false;lanB.position.set(s.lx,s.ly-1.6,s.lz);lanF.position.copy(lanB.position);const f=.93+.07*Math.sin(t*11)*Math.sin(t*7.3);lanF.material.color.setRGB(5*s.li*f,2.6*s.li*f,.9*s.li*f);if(lv)glow.add(s.lx,s.ly-.6,s.lz,3.4,1,.42,.12,.12*s.li);
 iR.begin();iP.begin();if(s.inR==1)for(let i=0;i<18;i++)iR.add(-6+Math.floor(i/2)*6.2-(t-A(19))*1.0+(i%2)*2.6,.3,i%2?2.7:-2.7,Math.PI,{t,ph:i*.27,walk:.45,lean:.18,s:1.02});if(s.inR==2)for(let i=0;i<20;i++){const x=-34+Math.floor(i/2)*6.4+(t-A(20))*9;if(x<84)iR.add(x,.3,i%2?2.7:-2.7,0,{t,ph:i*.27,walk:.8,lean:.18,s:1.02})}
 if(s.inR){const b=s.inR==1?1:-1;for(let i=0;i<5;i++){const x=s.inR==1?-6+i*12.4-(t-A(19)):-34+i*12.8+(t-A(20))*9;torch(x-b*1.5,11.4,i%2?3.4:-3.4,flick(t,i)*Math.min(1,s.li),.7)}}
 if(s.inP){iP.add(-28,.3,0,.15,{t,walk:.05,lean:.25,shield:0,arm:2.2,s:1.05});torch(-24.5,9.9,1.5,flick(t,1)*Math.min(1,s.li),.9)}iR.end();iP.end();
 if(s.spark){const u=t-A(5);glow.add(-20+Math.sin(u*1.3)*1.5,6+Math.sin(u*.9)*1.4,Math.cos(u*1.1)*1.6,.32,9,3.4,.6,ss(.6,1.4,u))}
 if(s.coals){fire.position.set(-52,5.4,0);fire.intensity=42*(.85+.15*Math.sin(t*6));glow.add(-52,3.6,0,5,1.2,.32,.05,.35);if(s.drop<1&&s.drop>0)put(cry,45,-52,lp(12,3.4,s.drop*s.drop),0,t*4,.8,1.3,.8,t*3,0);else put(cry,45,-52,3.4,0,1,.7,.5,.7,1,.4);cry.instanceMatrix.needsUpdate=true}
 if(s.csm>0){const sx=s.seep?-14:-52,n=s.seep?90:70;for(let i=0;i<n;i++){const h=hash(i,19),k=(t*(.16+.1*h)+h)%1,r=s.seep?6+4*k:1.5+5.5*k;const x=s.seep?sx-k*52*s.csm:sx+Math.sin(k*5+h*6)*3.2*k-k*4,y=s.seep?3+hash(i,2)*10:4+k*9,z=(hash(i,23)-.5)*(s.seep?11:3+8*k);dust(x,y,z,r,(s.seep?.42:.34)*s.csm*(1-k)*Math.min(1,k*6),s.seep?[.20,.16,.05]:[.34,.28,.07])}}}
function painted(s,t,l){setFill(s.fill,s.dig);rCr.begin();const lit=.3+.14*l.si;if(s.crew==1){for(let i=0;i<5;i++){const a=.5+i*.55,x=32+Math.cos(a)*24-6,z=26+Math.sin(a)*14;rCr.add(x-14,s.fill*62-9+4,z-20,Math.PI*.85+a*.2,{t,ph:i*.23,walk:.1,lean:.5+.4*Math.sin(t*3+i*1.3),arm:1.4+.8*Math.sin(t*3+i*1.3),arm2:1.4+.8*Math.sin(t*3+i*1.3),shield:0,s:1.7})}for(let i=0;i<60;i++){const h=hash(i,3),k=(t*1.1+h)%1;dust(18-h*30+(hash(i,4)-.5)*12,s.fill*62-8+26*(1-k*k),6-hash(i,6)*22,2+4*k,.5*(1-k*.6),[.62*lit,.46*lit,.3*lit])}}
 if(s.fill>.3&&!s.dig)for(let i=0;i<50;i++){const h=hash(i,3),k=(t*.9+h)%1;dust((h-.5)*120,60-k*(60-s.fill*50),-20+(hash(i,4)-.5)*40,2.5+4*k,.35*(1-k*.5),[.62*lit,.46*lit,.3*lit])}
 if(s.crew==2)for(let i=0;i<26;i++){const h=hash(i,3),k=(t*.8+h)%1;dust(-10+(h-.5)*46,40-k*10,-34+k*14,2+4*k,.4*(1-k)*s.dig,[.7*lit,.55*lit,.38*lit])}rCr.end()}
const _a=V(0,0,0),_b=V(0,0,0);let lastSet='';
function update(t){U.uTime.value=t;let i=0;while(i<SH.length-1&&t>=SH[i+1].t0)i++;const h=SH[i],t1=i+1<SH.length?SH[i+1].t0:DUR,u=cl((t-h.t0)/(t1-h.t0)),s=Object.assign({},W0,{spark:0});h.fn&&h.fn(s,t,u);const l=LOOK[h.lk];
 ext.visible=h.set=='ext';cut.visible=h.set=='cut';inn.visible=h.set=='inn';room.visible=h.set=='room';bw.visible=h.set=='bw';const dark=h.set=='inn'||h.set=='bw';lan.visible=dark;water.visible=ext.visible;rain.visible=false;sky.visible=!dark;fire.intensity=0;
 smoke.begin();glow.begin();if(ext.visible)exterior(s,t,l);if(cut.visible)cutaway(s,t,l);if(inn.visible)interior(s,t);if(room.visible)painted(s,t,l);
 if(bw.visible){const p=bw.w.geometry.attributes.position,q=t-h.t0;for(let k=0;k<p.count;k++){const r=Math.hypot(p.getX(k),p.getZ(k));let y=0;for(const b of[.35,1.25,2.1]){const d=q-b;if(d>0)y+=.16*Math.sin(r*4.6-d*15)*Math.exp(-d*1.5)*ss(d*4,d*4-2,r)}p.setY(k,y)}p.needsUpdate=true;bw.w.geometry.computeVertexNormals()}
 smoke.end();glow.end();
 const lf=.93+.07*Math.sin(t*11)*Math.sin(t*7.3);lan.position.set(s.lx,s.ly,s.lz);lan.intensity=dark?(bw.visible?210:92)*s.li*lf:0;if(cut.visible&&s.li>0&&!fire.intensity){fire.position.set(s.lx,s.ly,s.lz);fire.intensity=1100*s.li*lf}U.uLamp.value=0;U.uWet.value=0;
 const az=(l.az+(s.azr||0))*Math.PI/180,el=l.el*Math.PI/180;SKU.sd.value.set(Math.cos(az)*Math.cos(el),Math.sin(el),Math.sin(az)*Math.cos(el));SKU.sc.value.copy(l.sc).multiplyScalar(l.si/4);SKU.top.value.copy(l.top);SKU.hor.value.copy(l.hor);SKU.cl.value=l.cl;SKU.t.value=t;SKU.fl.value=0;
 const w=h.e?ss(h.e[0],h.e[1],u):u*u*(3-2*u)*.5+u*.5;_a.set(...h.p0).lerp(_b.set(...h.p1),w);const k=s.shk||0,dk=dark?.25:1;cam.position.set(_a.x+Math.sin(t*.7)*dk+k*Math.sin(t*61),_a.y+Math.sin(t*.9)*.6*dk+k*Math.cos(t*53),_a.z);cam.fov=h.f;cam.near=dark?.4:4;cam.updateProjectionMatrix();_a.set(...h.q0).lerp(_b.set(...h.q1),w);cam.lookAt(_a);cam.updateMatrixWorld();
 const sp=ext.visible?Math.min(760,cam.position.distanceTo(_a)*.95+60):room.visible?110:240;sun.color.copy(l.sc);sun.intensity=l.si;sun.visible=!dark;sun.target.position.copy(_a);sun.position.copy(_a).addScaledVector(SKU.sd.value,1500);const c=sun.shadow.camera;c.left=c.bottom=-sp;c.right=c.top=sp;c.near=200;c.far=3200;c.updateProjectionMatrix();sun.target.updateMatrixWorld();
 hemi.color.copy(l.top).lerp(l.hor,.45);hemi.groundColor.copy(l.hor).multiplyScalar(.45);hemi.intensity=dark?.17:l.am*.75;if(dark){hemi.color.set('#5f7fb8');hemi.groundColor.set('#3a3444')}bolt.intensity=0;scene.environmentIntensity=dark?0:l.am*.8;
 WU.t.value=t;WU.rain.value=0;WU.chop.value=.1;WU.amb.value=.12+.45*l.am*(l.hor.r+l.hor.g+l.hor.b)/3+.07*l.si;WU.deep.value.set('#1d5a5c');WU.shal.value.set('#7fa083');
 FU.fc.value.copy(l.fc);FU.dn.value=ext.visible?l.dn:0;FU.hz.value=ext.visible?l.hz:0;FU.fh.value=l.fh;FU.fb.value=ext.visible?PH*(h.lk=='dawn'?0:1):0;FU.cv.value=l.cv;FU.t.value=t;FU.fi.value=0;
 GU.ex.value=l.ex*(1-s.fade);GU.sh.value.setRGB(l.sh.x,l.sh.y,l.sh.z).multiplyScalar(1-s.fade);GU.hi.value.setRGB(l.hi.x,l.hi.y,l.hi.z);GU.sa.value=l.sa;GU.co.value=l.co;GU.t.value=t%1;if(h.t0!==lastSet){lastSet=h.t0;fc=0}}
function reflect(){vcam.copy(cam);const d=cam.getWorldDirection(new THREE.Vector3()),p=cam.position;vcam.position.set(p.x,-p.y,p.z);vcam.up.set(0,-1,0);vcam.lookAt(p.x+d.x*100,-(p.y+d.y*100),p.z+d.z*100);vcam.updateMatrixWorld();vcam.projectionMatrix.copy(cam.projectionMatrix);
 texM.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(vcam.projectionMatrix).multiply(vcam.matrixWorldInverse);
 water.visible=false;const rv=rain.visible;rain.visible=false;R.clippingPlanes=[new THREE.Plane(new THREE.Vector3(0,1,0),-.3)];R.setRenderTarget(refl);R.render(scene,vcam);R.clippingPlanes=[];water.visible=true;rain.visible=rv}
window.draw=t=>{update(t);if(fc++%8==0){const o=env;env=pm_.fromScene(es,0,1,9000,{size:64});scene.environment=env.texture;o&&o.dispose()}
 R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;if(water.visible)reflect();R.setRenderTarget(rt);R.render(scene,cam);
 FU.sm.value=sun.shadow.map?sun.shadow.map.texture:null;FU.sM.value.copy(sun.shadow.matrix);FU.cp.value.copy(cam.position);FU.iv.value.copy(cam.matrixWorld).multiply(cam.projectionMatrixInverse);
 pass(fogM,frt);const b=(s,d,x,y)=>{blM.uniforms.a.value=s.texture;blM.uniforms.d.value.set(x/s.width,y/s.height);pass(blM,d)};b(frt,frt2,1,0);b(frt2,frt,0,1);pass(mxM,hdr);pass(brM,BL[0][1]);b(BL[0][1],BL[0][0],1,0);b(BL[0][0],BL[0][1],0,1);b(BL[0][1],BL[0][0],0,.01);for(let i=1;i<6;i++){b(BL[i-1][0],BL[i][1],1,0);b(BL[i][1],BL[i][0],0,1)}
 pass(grM,null)};
window.shot=(t,q=.96)=>{draw(t);return R.domElement.toDataURL('image/jpeg',q)};window.READY=1;
