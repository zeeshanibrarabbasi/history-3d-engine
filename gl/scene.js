import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const Q=new URLSearchParams(location.search),W=+(Q.get('w')||1920),H=+(Q.get('h')||1080);
const T=await (await fetch('/out/t.json')).json(),S=T.map(a=>a[0]),E=T.map(a=>a[1]),DUR=E[6]+1.6;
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
// ---------- shape of the land
const TAU=Math.PI*2,kI=a=>1+.05*Math.sin(2*a+1.2)+.03*Math.sin(3*a+4)+.018*Math.sin(5*a+2);
const isl=(x,y)=>{const a=Math.atan2(y/270,x/185);return (kI(a)-Math.hypot(x/185,y/270))*215};
const coast=y=>700+26*Math.sin(y/90)+14*Math.sin(y/37+1);
const half=(x,q)=>{const u=cl((x-170)/530);return 25+3*Math.sin(x/17)+2*Math.sin(x/7.3)+q*(95+150*Math.pow(u,1.6)+110*Math.pow(1-u,3)+14*Math.sin(x/60))};
const n2=(x,y)=>fb(x/90+50,y/90+50,1024,4);
function dist(x,y,p,q){const a=isl(x,y),b=x-coast(y);let c=-999;if(p>0){const x0=lp(705,155,p);c=Math.min(half(x,q)-Math.abs(y),x-x0+6*Math.sin(y/9))}return[a,b,c]}
function height(x,y,p,q,N){const[a,b,c]=dist(x,y,p,q);const f=(d,top,sl)=>d>0?top*(1-Math.exp(-d/9)):Math.max(-26,d*sl);
 let h=f(a,6.5,.32)+(a>0?(N-.5)*3*cl(a/20):0);let m=f(b,4,.13)+(b>0?b*.006+(N-.45)*14*cl(b/160):0);if(b>650)m+=Math.pow((b-650)/900,1.35)*330*(.35+1.2*N);
 let r=c>-90?f(c,lp(5,4,q),lp(.55,.16,q))+(c>0?(N-.5)*2:0):-26;return Math.max(h,m,r)}
const NX=430,NY=330,wx=u=>{const v=u*2-1;return 330+v*620+Math.pow(Math.abs(v),4)*Math.sign(v)*2700},wy=u=>{const v=u*2-1;return v*430+Math.pow(Math.abs(v),4)*Math.sign(v)*2600};
const lg=new THREE.BufferGeometry(),lp_=new Float32Array(NX*NY*3),lc=new Float32Array(NX*NY*3),LN=new Float32Array(NX*NY),LX=[],LY=[];
{const ix=[];for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const x=wx(i/(NX-1)),y=wy(j/(NY-1)),k=j*NX+i;LX[k]=x;LY[k]=y;LN[k]=n2(x,y);lp_[k*3]=x;lp_[k*3+2]=y;if(i<NX-1&&j<NY-1)ix.push(k,k+NX,k+1,k+1,k+NX,k+NX+1)}
 lg.setIndex(ix);lg.setAttribute('position',new THREE.BufferAttribute(lp_,3));lg.setAttribute('color',new THREE.BufferAttribute(lc,3))}
const HN=384,HX0=-420,HX1=1100,HY0=-760,HY1=760,hd=new Float32Array(HN*HN),ht=new THREE.DataTexture(hd,HN,HN,THREE.RedFormat,THREE.FloatType);ht.magFilter=ht.minFilter=THREE.LinearFilter;R.getContext().getExtension('OES_texture_float_linear');
const land=new THREE.Mesh(lg,M.land);land.receiveShadow=true;land.frustumCulled=false;scene.add(land);
let lastL='';function setLand(p,q,g){const key=p.toFixed(3)+q.toFixed(3)+g.toFixed(2);if(key===lastL)return;lastL=key;const c1=new THREE.Color('#d9b176'),c2=new THREE.Color('#8f7d4a'),c3=new THREE.Color('#b8946a'),c4=new THREE.Color('#7c6a58'),k=new THREE.Color();
 for(let i=0;i<LX.length;i++){const x=LX[i],y=LY[i],n=LN[i],h=height(x,y,p,q,n);lp_[i*3+1]=h;k.copy(c1);k.lerp(c2,ss(.44,.6,n)*.75*(x>760?1:.25));k.lerp(c4,ss(30,120,h));if(p>0&&x>150&&x<712&&isl(x,y)<0)k.lerp(c3,(1-q)*.8);if(h<1.2)k.multiplyScalar(.72);lc[i*3]=k.r;lc[i*3+1]=k.g;lc[i*3+2]=k.b}
 lg.attributes.position.needsUpdate=lg.attributes.color.needsUpdate=true;lg.computeVertexNormals();
 for(let j=0;j<HN;j++)for(let i=0;i<HN;i++){const x=lp(HX0,HX1,i/(HN-1)),y=lp(HY0,HY1,j/(HN-1));hd[j*HN+i]=height(x,y,p,q,.5)}ht.needsUpdate=true}
const gh=(x,y)=>Math.max(2,isl(x,y)>0?6.5*(1-Math.exp(-isl(x,y)/9)):4+Math.max(0,x-coast(y))*.006);
// ---------- ancient houses, three detailed designs
const win=(L,w,d,h,n)=>{for(const[s,a]of[[1,0],[-1,0],[1,1],[-1,1]])for(let i=0;i<n;i++){const o=(i-(n-1)/2)*(w/(n+.4));if(a)L.push(B(.5,2.6,1.7,s*(w/2+.02),h,o));else L.push(B(1.7,2.6,.5,o,h,s*(d/2+.02)))}};
const par=(w,d,y,t=1,h=1.6)=>[B(w+.6,h,t,0,y,d/2),B(w+.6,h,t,0,y,-d/2),B(t,h,d,w/2,y,0),B(t,h,d,-w/2,y,0)];
const beams=(w,d,y)=>{const a=[];for(let i=-3;i<=3;i++){a.push(B(.7,.7,d+3,i*w/7.6,y,0))}return a};
const frames=(w,d,h)=>[B(4,.5,1.1,0,6.2,d/2+.2),B(2.4,.45,.9,-w/4,h+2.7,d/2+.2),B(2.4,.45,.9,w/4,h+2.7,d/2+.2)];
const HV=[];{let wa=[],l=[];wa.push(B(18,17,18),...par(18,18,17),B(7,6,7,-4,17,-4),...par(7,7,23,.7,1));win(l,18,18,10.5,3);HV.push({wall:MG(wa),wood:MG([...beams(18,18,14.6),...frames(18,18,10.5),B(8,.5,5,3,8.2,10.5),B(.6,8,.6,-.6,0,12.6),B(.6,8,.6,6.6,0,12.6),B(3,5.6,.5,3,0,9.1),B(2,9,.5,7,17,-6)]),lamp:MG(l)})
 wa=[B(17,15,19),B(18,1,20,0,14.5,0),prism(17,7.5,18.4,0,15.4,0)];l=[];win(l,17,19,8.8,3);HV.push({wall:MG(wa),tile:MG((()=>{const a=[];for(const s of[-1,1]){const g=new THREE.BoxGeometry(12.6,.9,21.5);g.rotateZ(-s*.72);g.translate(s*4.7,19.4,0);a.push(g)}a.push(B(1.6,1.2,21.8,0,22.7,0));return a})()),wood:MG([...frames(17,19,8.8),B(3.2,6,.5,0,0,9.6),B(17.6,.7,.9,0,13.6,9.8)]),lamp:MG(l)});
 wa=[B(19,10,19),...par(19,19,10,.9,1.3),B(12,22,12,-3.2,0,-3.2),...par(12,12,22,.9,1.4)];l=[];win(l,19,19,4.8,3);const l2=[];win(l2,12,12,15.5,2);l2.forEach(g=>g.translate(-3.2,0,-3.2));HV.push({wall:MG(wa),wood:MG([...beams(12,12,20).map(g=>g.translate(-3.2,0,-3.2)),B(3,5.4,.5,5,0,9.6),B(9,.4,5.5,4,10+5,5),B(.5,5,.5,.2,10,7.4),B(.5,5,.5,8,10,7.4)]),lamp:MG([...l,...l2])})}
const OCH=['#ead2a6','#dcbb8a','#f0dcb6','#cfa878','#e6c69a','#f3e4c6'];
function houses(list){const o=[0,1,2].map(v=>{const L=list.filter(h=>h.v===v),k={L};for(const p of['wall','tile','wood','lamp'])if(HV[v][p]){k[p]=inst(HV[v][p],p=='wall'?M.plaster:p=='lamp'?lamp:M[p],L.length,ancient,p!='lamp');L.forEach((h,i)=>{if(p=='wall')k[p].setColorAt(i,new THREE.Color(h.c));if(p=='lamp')k[p].setColorAt(i,new THREE.Color(0,0,0))})}return k});
 return(kf,lf)=>{for(const k of o){k.L.forEach((h,i)=>{const s=Math.max(.001,kf(h));for(const p of['wall','tile','wood','lamp'])if(k[p]){put(k[p],i,h.x,gh(h.x,h.y)-1.2-(1-s)*3,h.y,h.r,h.s,h.s*h.hh*s,h.s,(1-s)*.12*Math.sin(h.ph*40));if(p=='lamp'){const a=h.ph<.62?lf*(.5+h.ph)*(1+.12*Math.sin(U.uTime.value*7+h.ph*80)):.015;k[p].setColorAt(i,_c.setRGB(3.2*a,1.45*a,.42*a))}}});for(const p of['wall','tile','wood','lamp'])if(k[p]){k[p].instanceMatrix.needsUpdate=true;if(p=='lamp')k[p].instanceColor.needsUpdate=true;k[p].visible=k.L.some(h=>kf(h)>.02)}}}}
const _c=new THREE.Color();const dsI=inst(new THREE.BoxGeometry(13,1.1,3.2),lamp,26,scene,false);for(let i=0;i<26;i++)dsI.setColorAt(i,new THREE.Color(1,1,1));
const inE=(x,y,k)=>(x/(185*k))**2+(y/(270*k))**2<1,mk=(x,y,s)=>({x,y,s,r:Math.floor(rnd()*4)*Math.PI/2+ru(-.09,.09),v:Math.floor(rnd()*3),hh:ru(.75,1.35),c:pick(OCH),ph:rnd()});
const cityL=[],oldL=[];for(let gx=-150;gx<=150;gx+=24)for(let gy=-234;gy<=234;gy+=24){const x=gx+ru(-3,3),y=gy+ru(-3,3);if(inE(x,y,.75)&&!(Math.abs(x+20)<48&&Math.abs(y+30)<58))cityL.push(mk(x,y,ru(.95,1.1)))}
for(let gx=768;gx<960;gx+=29)for(let gy=-330;gy<-55;gy+=29)oldL.push(mk(gx+ru(-5,5),gy+ru(-5,5),ru(.95,1.15)));
const setCity=houses(cityL),setOld=houses(oldL);
// temple
{const g=new THREE.Group();const st=[B(66,2.4,84),B(62,2.4,80,0,2.4,0),B(58,2.4,76,0,4.8,0),B(34,24,52,0,7.2,0),B(56,2,74,0,33,0),B(58,2.4,76,0,35,0),prism(58,13,74,0,37.4,0)];const col=(x,z)=>{const c=new THREE.CylinderGeometry(1.9,2.4,23,16,4),p=c.attributes.position;for(let i=0;i<p.count;i++){const a=Math.atan2(p.getZ(i),p.getX(i)),k=1-.09*(Math.round(a/TAU*16)%2);p.setX(i,p.getX(i)*k);p.setZ(i,p.getZ(i)*k)}c.translate(x,18.7,z);st.push(c,B(6,1.2,6,x,7.2,z),B(6,1.6,6,x,30.2,z),Cy(3.2,2,1.4,12,x,29,z))};
 for(let i=0;i<8;i++)for(const x of[-25,25])col(x,-33+i*9.43);for(let i=1;i<5;i++)for(const z of[-33,33])col(-25+i*10,z);
 const m=new THREE.Mesh(MG(st),M.marble);const rf=[];for(const s of[-1,1]){const b=new THREE.BoxGeometry(34,1.2,80);b.rotateZ(-s*.42);b.translate(s*15,44.3,0);rf.push(b)}rf.push(B(2,1.6,81,0,51,0));const r=new THREE.Mesh(MG(rf),M.tile);const go=new THREE.Mesh(MG([...[-38,38].map(z=>{const s=new THREE.SphereGeometry(2.2,12,8);s.translate(0,54,z);return s})]),new THREE.MeshStandardMaterial({color:0xffc861,metalness:1,roughness:.25}));
 for(const o of[m,r,go]){o.castShadow=o.receiveShadow=true;g.add(o)}g.position.set(-20,5.5,-30);ancient.add(g);ancient.temple=g}
// city wall
const WP=[];{const n=44;for(let i=0;i<n;i++){const a=i/n*TAU,k=kI(a)*.885;WP.push([185*k*Math.cos(a),270*k*Math.sin(a)])}}
const segG=(()=>{const a=[B(30.5,34,9),B(30.5,3,11,0,0,.4),B(30.5,1.2,11,0,31,.6)];for(let i=0;i<5;i++)a.push(B(3.6,4.6,2.6,-12.4+i*6.2,34,3.6));a.push(B(3.4,26,2.4,-7.5,0,5),B(3.4,26,2.4,7.5,0,5));return MG(a)})();
const slitG=MG([-10,0,10].map(x=>B(.9,4,.4,x,22,4.6)));
const twG=(()=>{const a=[B(24,54,24),B(27,3,27,0,0,0),B(27,2,27,0,50,0),B(28,3,28,0,52,0)];for(let i=0;i<4;i++)for(const s of[-1,1]){a.push(B(3.6,5,2.6,-12+i*8,55,s*12.6),B(2.6,5,3.6,s*12.6,55,-12+i*8))}for(let i=0;i<5;i++)for(const s of[-1,1]){a.push(B(1.4,2.6,3,-10+i*5,47.4,s*12.6),B(3,2.6,1.4,s*12.6,47.4,-10+i*5))}return MG(a)})();
const twL=MG([[0,1],[0,-1],[1,0],[-1,0]].flatMap(([a,b])=>[34,42].map(h=>B(a?.5:1.8,3.4,a?1.8:.5,a*12.1,h,b*12.1))));
const wallI=inst(segG,M.stone,44),slitI=inst(slitG,dark,44,ancient,false),twI=inst(twG,M.stone,11),twLi=inst(twL,lamp,11,ancient,false);
for(let i=0;i<44;i++)wallI.setColorAt(i,new THREE.Color(pick(['#e3c596','#d9b885','#ead0a4'])));for(let i=0;i<11;i++){twI.setColorAt(i,new THREE.Color('#e6cba0'));twLi.setColorAt(i,new THREE.Color(1,1,1))}
function setWall(br,al,lf){for(let i=0;i<44;i++){const a=WP[i],b=WP[(i+1)%44],mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,an=Math.atan2(b[1]-a[1],b[0]-a[0]),L=Math.hypot(b[0]-a[0],b[1]-a[1]),hit=mx>0&&Math.abs(my)<40,f=(hit?1-.84*br:1)*al;for(const k of[wallI,slitI])put(k,i,mx,5-(hit?br*4:0),my,-an+Math.PI,L/30.5*1.02,Math.max(.001,f),1,hit?br*.3:0,hit?br*.05*Math.sin(i):0)}
 for(let i=0;i<11;i++){const a=WP[(i*4+2)%44],an=Math.atan2(a[1],a[0]);for(const k of[twI,twLi])put(k,i,a[0],4.5,a[1],-an,1,Math.max(.001,al),1);twLi.setColorAt(i,_c.setRGB(3*lf,1.3*lf,.38*lf))}
 for(const k of[wallI,slitI,twI,twLi])k.instanceMatrix.needsUpdate=true;twLi.instanceColor.needsUpdate=true}
// people
function person(carry){const a=[tint(Cy(1.5,2.1,4.6,8,0,3.4,0),carry?'#a88455':'#a3201a'),tint(B(.9,3.6,.9,0,0,.8),'#7a4a30'),tint(B(.9,3.6,.9,0,0,-.8),'#7a4a30'),tint(new THREE.SphereGeometry(1.15,8,6).translate(0,9.2,0),'#b77b4d')];
 if(carry)a.push(tint(B(4,2.6,3.4,-.4,10.4,0,.3),'#d8c19a'),tint(B(.7,4,.7,0,6.6,1.6),'#b77b4d'),tint(B(.7,4,.7,0,6.6,-1.6),'#b77b4d'));
 else a.push(tint(new THREE.SphereGeometry(1.4,8,5,0,TAU,0,1.7).translate(0,9.5,0),'#c9913a'),tint(B(2.8,1.3,.4,.3,10.6,0),'#d8d0c0'),tint(Cy(2.2,2.2,.5,12).rotateZ(Math.PI/2).translate(-1.5,6,-.8),'#d29a3e'),tint(Cy(.17,.17,24,5,-.5,0,2.1),'#6b4428'),tint(new THREE.ConeGeometry(.42,2,5).translate(-.5,25,2.1),'#e8e2d2'));return MG(a)}
const army=[];for(let bx=0;bx<4;bx++)for(let by=0;by<3;by++)for(let i=0;i<7;i++)for(let j=0;j<9;j++)army.push([775+bx*62+i*7.2,75+by*92+j*8.2,rnd()]);
const armyI=inst(person(0),solid(0xffffff,.6),army.length),wkI=inst(person(1),solid(0xffffff),60),guI=inst(person(0),solid(0xffffff,.6),70);
// siege towers
{}const siege=[];for(let s=0;s<2;s++){const g=new THREE.Group(),a=[],w=[];[[27,30,0],[23,28,30],[19,24,58]].forEach(([k,h,y])=>{a.push(B(k,h,k,0,y,0),B(k+3,1.6,k+3,0,y+h-1,0));for(const sx of[-1,1])for(const sz of[-1,1])w.push(B(2,h,2,sx*k/2,y,sz*k/2));for(const sz of[-1,1]){const d=B(1.3,h*1.05,1,0,y,sz*(k/2+.4));d.rotateZ(0);w.push(d);const e=new THREE.BoxGeometry(1.2,Math.hypot(h,k)*.92,.9);e.rotateZ(.72);e.translate(0,y+h/2,sz*(k/2+.5));w.push(e)}});
 for(const x of[-9,9])for(const z of[-14,14]){const c=Cy(4.5,4.5,2.6,14);c.rotateX(Math.PI/2);c.translate(x,3,z);w.push(c)}for(let i=0;i<4;i++)w.push(B(2.6,3.4,2.6,-7.5+i*5,82,-8.4),B(2.6,3.4,2.6,-7.5+i*5,82,8.4));w.push(Cy(.4,.4,22,6,0,82,0));
 const m1=new THREE.Mesh(MG(a),M.wood),m2=new THREE.Mesh(MG(w),mat('wood',1/5,{color:0x6d4526})),m3=new THREE.Mesh(MG([[0,20],[30,18],[58,14]].flatMap(([y,k])=>[B(.5,7,4.4,-(k/2+4),y+13,0),B(4.4,7,.5,0,y+13,k/2+4)])),dark);const fg=new THREE.PlaneGeometry(15,8,10,3);fg.translate(7.5,0,0);const fl=new THREE.Mesh(fg,new THREE.MeshStandardMaterial({color:0xb01c14,side:2,roughness:.8}));fl.position.set(0,99,0);g.add(m1,m2,m3,fl);g.fl=fl;g.traverse(o=>{o.castShadow=o.receiveShadow=true});ancient.add(g);siege.push(g)}
// ships
const ships=[[255,-190],[330,150],[60,345],[-260,40],[420,-240],[330,-60]].map(([x,y])=>{const g=new THREE.Group(),L=54,hg=new THREE.BoxGeometry(L,7,10,24,3,4),p=hg.attributes.position;for(let i=0;i<p.count;i++){const u=p.getX(i)/L*2,v=p.getY(i)/3.5,k=Math.sqrt(Math.max(0,1-Math.pow(Math.abs(u),2.6)));p.setZ(i,p.getZ(i)*k*(.62+.38*v));p.setY(i,p.getY(i)+Math.pow(Math.abs(u),3)*(u<0?11:5)+2.4)}hg.computeVertexNormals();
 const w=[Cy(.6,.8,38,8,0,4,0),B(.9,.9,30,0,37,0)];for(let i=0;i<14;i++)w.push(B(2,.5,8.6,-18+i*2.8,5,0));const h=new THREE.Mesh(hg,mat('wood',1/7,{color:0x7d4527}));const sp=new THREE.PlaneGeometry(28,24,12,10),q=sp.attributes.position;for(let i=0;i<q.count;i++)q.setZ(i,6*Math.cos(q.getX(i)/28*Math.PI)*Math.cos(q.getY(i)/30*Math.PI));sp.rotateY(Math.PI/2);sp.computeVertexNormals();const sa=new THREE.Mesh(sp,new THREE.MeshStandardMaterial({color:0x7b2390,side:2,roughness:.85}));sa.position.set(1,24.5,0);
 const oa=[];for(let i=0;i<15;i++)for(const s of[-1,1]){const o=new THREE.BoxGeometry(.45,.45,14);o.rotateX(s*.42);o.translate(-19+i*2.8,1.6,s*9.6);oa.push(o)}const or=new THREE.Mesh(MG(oa),new THREE.MeshStandardMaterial({color:0xcaa873}));const md=new THREE.Mesh(MG(w),M.wood);const ln=new THREE.Mesh(new THREE.SphereGeometry(1,8,6),new THREE.MeshBasicMaterial({color:new THREE.Color(6,2.6,.7)}));ln.position.set(-25,17,0);
 g.add(h,md,sa,or,ln);g.or=or;g.x=x;g.y=y;g.h=ru(-.5,.5);g.traverse(o=>o.castShadow=true);ancient.add(g);return g});
// rubble, boulders
const rockG=(()=>{const g=new THREE.IcosahedronGeometry(1,1),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=.78+.4*hash(Math.round(x*50),Math.round(y*50+z*170));p.setXYZ(i,x*k,y*k*.8,z*k)}g.computeVertexNormals();return g})();
const RB=[];for(let i=0;i<950;i++){const e=rnd()<.72;const x=ru(165,722);RB.push([x,(e?(rnd()<.5?-1:1)*ru(.86,1.16):ru(-.8,.8))*25,e?ru(2.2,5.4):ru(.8,2),ru(0,6)])}
const rbI=inst(rockG,M.rock,RB.length);const ST=[];for(let i=0;i<130;i++)ST.push([rnd(),pick(oldL),ru(-20,20),ru(2.2,4.2),rnd()]);const stI=inst(rockG,M.rock,130),dbI=inst(rockG,M.rock,110),DB=[];for(let i=0;i<110;i++)DB.push([ru(-34,34),ru(10,38),ru(-6,34),ru(8,42),ru(-13,13),ru(1.6,5),rnd()]);
// palms
const leaf=a=>{const g=new THREE.PlaneGeometry(9,1.8,5,1),p=g.attributes.position;for(let i=0;i<p.count;i++){const u=(p.getX(i)+4.5)/9;p.setXYZ(i,u*8.5,2.2*u-5.2*u*u,p.getY(i)*(1-u*.7))}g.rotateY(a);g.translate(0,15,0);return tint(g,'#5f8a3c')};
const pg=MG([tint(Cy(.55,.95,15,7),'#8a6a48'),...[0,1,2,3,4,5,6,7,8].map(i=>leaf(i*TAU/9))]);pg.computeVertexNormals();const pm=new THREE.MeshStandardMaterial({vertexColors:true,side:2,roughness:.8});
const PL=[];for(let i=0;i<150;i++){const x=ru(745,1500),y=ru(-700,700);if(!(x<985&&y>-350&&y<350))PL.push([x,y,ru(.8,1.4),ru(0,6)])}for(let i=0;i<14;i++)PL.push([ru(738,760),ru(-340,-60),ru(1,1.4),ru(0,6)]);
const plI=inst(pg,pm,PL.length,scene);PL.forEach((p,i)=>put(plI,i,p[0],height(p[0],p[1],0,0,n2(p[0],p[1]))-1,p[1],p[3],p[2],p[2],p[2]));
// ---------- the city of today
const MV=[3,5,8].map((n,v)=>{const w=[17,15,16][v],h=n*3.3,a=[B(w,h,w)];for(let i=1;i<=n;i++)a.push(B(w+.9,.45,w+.9,0,i*3.3-.2,0));for(let i=1;i<n;i++)a.push(B(w*.55,.35,2.4,0,i*3.3,w/2+1),B(w*.55,1.1,.2,0,i*3.3,w/2+2.1),B(2.4,.35,w*.4,w/2+1,i*3.3,0),B(.2,1.1,w*.4,w/2+2.1,i*3.3,0));a.push(...par(w,w,h,.5,1.2),B(4.5,3,4.5,-3,h,-3),Cy(1.3,1.3,2.4,10,4,h+.8,3),Cy(1.3,1.3,2.4,10,4,h+.8,-1),B(1.8,1.2,1.2,-4,h,5));return MG(a)});
const MO=[],TR=[];for(let x=-150;x<880;x+=23)for(let y=-330;y<=330;y+=23){const X=x+ru(-3,3),Y=y+ru(-3,3),ok=inE(X,Y,.86)||(X>150&&X<710&&Math.abs(Y)<half(X,1)*.86)||(X>coast(Y)+18);if(ok&&Math.abs(Y)>13){if(rnd()<.8)MO.push([X,Y,pick([0,0,1,1,1,2]),rnd(),pick(['#f4ede0','#e9dfcf','#dfe4e6','#f3dfc2','#d8c3ae','#efe7dc'])]);else TR.push([X,Y,ru(.8,1.2),rnd()])}}
const moI=MV.map((g,v)=>{const L=MO.filter(m=>m[2]===v),k=inst(g,M.modern,L.length,newer);k.L=L;L.forEach((m,i)=>k.setColorAt(i,new THREE.Color(m[4])));return k});const trI=inst(pg,pm,TR.length,newer);
const road=new THREE.Mesh((()=>{const g=new THREE.PlaneGeometry(1500,13,300,1);g.rotateX(-Math.PI/2);g.translate(640,0,0);return g})(),new THREE.MeshStandardMaterial({color:0x4a4744,roughness:.85}));road.receiveShadow=true;newer.add(road);const lpI=inst(MG([B(.4,9,.4),B(.4,.4,3,0,9,1.4)]),dark,60,newer),lbI=inst(new THREE.SphereGeometry(.75,6,5),lamp,60,newer,false);for(let i=0;i<60;i++){lbI.setColorAt(i,new THREE.Color(1,1,1))}
// ---------- light, sky
const sun=new THREE.DirectionalLight(0xffffff,3);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0008;sun.shadow.normalBias=1.2;scene.add(sun,sun.target);const hemi=new THREE.HemisphereLight(0xffffff,0x886644,1);scene.add(hemi);const fire=new THREE.PointLight(0xff7a28,0,420,1.4);scene.add(fire);const bolt=new THREE.DirectionalLight(0xaec4ff,0);bolt.position.set(-300,500,-200);scene.add(bolt);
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
 vec2 hu=(w.xz-vec2(${HX0}.,${HY0}.))/vec2(${HX1-HX0}.,${HY1-HY0}.);float b=-26.;if(hu.x>0.&&hu.x<1.&&hu.y>0.&&hu.y<1.)b=texture2D(tH,hu).r;else if(w.x>700.)b=-1.;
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
const FU={tD:{value:rt.depthTexture},iv:{value:new THREE.Matrix4()},cp:{value:new THREE.Vector3()},sm:{value:null},sM:{value:new THREE.Matrix4()},sd:SKU.sd,sc:SKU.sc,fc:{value:new THREE.Color()},dn:{value:0},hz:{value:0},fh:{value:60},t:{value:0},fp:{value:new THREE.Vector3()},fi:{value:0},fl:SKU.fl,cv:{value:1}};
const fogM=SM(FU,NG+`
#include <packing>
varying vec2 v;uniform sampler2D tD,sm;uniform mat4 iv,sM;uniform vec3 cp,sd,sc,fc,fp;uniform float dn,hz,fh,t,fi,fl,cv;void main(){float d=texture2D(tD,v).r;vec4 q=iv*vec4(vec3(v,d)*2.-1.,1.);vec3 P=q.xyz/q.w,r=P-cp;float L=length(r);r/=L;float mx=min(L,4200.);
 // march only inside the layer
 float yt=fh*3.2,t0=0.,t1=mx;if(r.y<-.0005){if(cp.y>yt)t0=(yt-cp.y)/r.y;}else if(r.y>.0005&&cp.y<yt)t1=min(t1,(yt-cp.y)/r.y);else if(cp.y>yt)t1=0.;
 float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),tr=1.;vec3 s=vec3(0.);const int N=26;float st=max(t1-t0,0.)/float(N);float g=max(dot(r,sd),0.);float ph=.35+1.9*pow(g,7.);
 if(t1>t0)for(int i=0;i<N;i++){float a=t0+(float(i)+j)*st;vec3 p=cp+r*a;float n=fbm(p*vec3(.0085,.016,.0085)+vec3(t*.10,-t*.03,t*.06));float de=dn*exp(-max(p.y,0.)/fh)*smoothstep(.36,.60,n+cv);
  vec4 h=sM*vec4(p,1.);float li=1.;if(h.x>0.&&h.x<1.&&h.y>0.&&h.y<1.&&h.z<1.)li=step(h.z-.003,unpackRGBAToDepth(texture2D(sm,h.xy)));
  vec3 e=fc*(1.+fl*5.)+sc*ph*li*.42;float fd=length(p-fp);e+=fi*vec3(1.,.36,.08)*exp(-fd*fd/9000.);float x=exp(-de*st);s+=tr*(1.-x)*e;tr*=x;}
 float hzx=exp(-hz*min(L,9000.)*.001*(d>=1.?.35:1.));s=s+tr*(1.-hzx)*(fc*1.05+sc*.13*pow(g,5.));tr*=hzx;gl_FragColor=vec4(s,tr);}`);
const blM=SM({a:{value:null},d:{value:new THREE.Vector2()}},'varying vec2 v;uniform sampler2D a;uniform vec2 d;void main(){vec4 c=texture2D(a,v)*.227;c+=(texture2D(a,v+d*1.385)+texture2D(a,v-d*1.385))*.316;c+=(texture2D(a,v+d*3.23)+texture2D(a,v-d*3.23))*.0703;gl_FragColor=c;}');
const mxM=SM({a:{value:rt.texture},f:{value:frt.texture}},'varying vec2 v;uniform sampler2D a,f;void main(){vec4 g=texture2D(f,v);gl_FragColor=vec4(min(texture2D(a,v).rgb,vec3(40.))*g.a+g.rgb,1.);}');
const brM=SM({a:{value:hdr.texture}},'varying vec2 v;uniform sampler2D a;void main(){vec3 c=texture2D(a,v).rgb;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.85,1.9,l),1.);}');
const GU={a:{value:hdr.texture},ex:{value:1},sh:{value:new THREE.Color()},hi:{value:new THREE.Color()},sa:{value:1},co:{value:1},bl:{value:1},t:{value:0}};BL.forEach((b,i)=>GU['b'+i]={value:b[0].texture});
const grM=SM(GU,`varying vec2 v;uniform sampler2D a,b0,b1,b2,b3,b4,b5;uniform float ex,sa,co,bl,t;uniform vec3 sh,hi;vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec3 c=texture2D(a,v).rgb;c+=bl*(texture2D(b0,v).rgb*.30+texture2D(b1,v).rgb*.26+texture2D(b2,v).rgb*.22+texture2D(b3,v).rgb*.18+texture2D(b4,v).rgb*.14+texture2D(b5,v).rgb*.10);c*=ex;c=aces(c*.8);c=pow(c,vec3(1./2.2));float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,sa);c=mix(vec3(.45),c,co);c+=sh*(1.-smoothstep(0.,.55,l))+hi*smoothstep(.4,1.,l);vec2 q=v-.5;c*=1.-.34*smoothstep(.12,.75,dot(q,q)*1.35);c+=(fract(sin(dot(v*vec2(1920.,1080.)+t*61.,vec2(12.9898,78.233)))*43758.5)-.5)*.016;gl_FragColor=vec4(c,1.);}`);
// ---------- the look over time: azimuth, elevation, sun colour, power, sky top, horizon, ambient, fog colour, fog, haze, fog height, clouds, exposure, lamps, rain, chop, shadow tint, light tint, sat, contrast, fog cover
const L=(t,az,el,sc,si,top,hor,am,fc,dn,hz,fh,cl,ex,la,ra,ch,sh,hi,sa,co,cv)=>({t,az,el,sc:C(sc),si,top:C(top),hor:C(hor),am,fc:C(fc),dn,hz,fh,cl,ex,la,ra,ch,sh:new THREE.Vector3(...sh),hi:new THREE.Vector3(...hi),sa,co,cv});
const LK=[
 L(0,150,11,'#ffb272',3.9,'#2f5590','#e59a6c',.80,'#a87a72',.0010,.07,22,.35,1.06,.9,0,0,[-.012,.004,.03],[.03,.012,-.02],1.14,1.08,.0),
 L(E[0],150,9,'#ffa662',3.8,'#2e4d80','#df9068',.80,'#a07478',.0010,.085,24,.45,1.06,.9,0,.05,[-.012,.004,.03],[.03,.012,-.02],1.14,1.08,.0),
 L(E[1]-.5,140,8,'#ff9658',3.6,'#283c64','#b87764',.75,'#80666e',.0010,.12,26,.65,1.12,1.2,0,.25,[-.01,.004,.03],[.028,.01,-.016],1.08,1.08,.0),
 L(S[2]+1.6,130,14,'#c9a58c',2.0,'#262f41','#6f6a70',1.0,'#5c5c68',.0014,.24,40,.95,1.22,1.25,.12,.7,[-.012,.004,.03],[.012,.008,0],.96,1.08,.05),
 L(S[3]+.1,120,30,'#93a8cc',1.25,'#141c2c','#36435a',.95,'#2f3b50',.0018,.34,50,1,1.42,1.5,1,1,[-.014,.004,.036],[.01,.008,.004],.95,1.10,.1),
 L(E[3],120,30,'#93a8cc',1.2,'#141c2c','#36435a',.95,'#2f3b50',.0018,.34,50,1,1.42,1.5,.9,.9,[-.014,.004,.036],[.01,.008,.004],.95,1.10,.1),
 L(S[4]+.7,115,24,'#a9b0d0',1.35,'#1b2338','#5a5468',.95,'#4a4458',.0014,.24,40,.9,1.4,1.5,.12,.45,[-.012,.0,.034],[.03,.012,-.012],1.06,1.10,.05),
 L(E[4]+.4,110,14,'#ffb58c',1.9,'#33415f','#a8808a',1.0,'#7d6f7e',.0014,.2,36,.7,1.3,1.2,0,.25,[-.01,.0,.03],[.024,.01,-.008],1.05,1.06,.05),
 L(S[5]+1.9,100,16,'#ffd9b8',2.6,'#5f7b9e','#b8a6a4',.85,'#77727e',.0090,.14,24,.7,1.14,.7,0,.15,[-.006,.002,.02],[.014,.008,0],1.02,1.06,.02),
 L(S[5]+3.6,70,20,'#ffd8b0',3.4,'#6a86a4','#c4b0a4',.85,'#7f7c86',.0230,.13,30,.7,1.05,.2,0,.1,[-.004,.002,.016],[.012,.006,0],1.05,1.10,.055),
 L(E[5]-1.0,45,16,'#ffcf9c',3.7,'#6b90b4','#dcbc9f',.9,'#93868a',.0210,.12,28,.55,1.05,.3,0,.05,[-.004,.002,.016],[.018,.008,-.006],1.08,1.10,.04),
 L(S[6]+.2,38,12,'#ffc48a',3.6,'#3f78b4','#f0b78a',.85,'#a88f8a',.0016,.09,28,.35,1.0,.8,0,0,[-.012,.004,.026],[.028,.012,-.016],1.16,1.06,.12),
 L(DUR,36,11,'#ffbc80',3.9,'#336fb0','#f0b082',.85,'#a88a84',.0008,.05,24,.3,1.02,1.0,0,0,[-.012,.004,.028],[.03,.012,-.018],1.18,1.07,.0)];
function look(t){let i=0;while(i<LK.length-2&&t>LK[i+1].t)i++;const a=LK[i],b=LK[i+1],u=ss(a.t,b.t,t),o={};for(const k in a)o[k]=a[k].clone?a[k].clone().lerp(b[k],u):lp(a[k],b[k],u);return o}
// ---------- camera: position, target, shadow span
const K=(t,a,b,s,f)=>[t,a,b,s,f];const CK=[
 K(0,[330,26,395],[10,30,10],330,34),K(2.0,[372,52,430],[25,26,15],340,34),K(E[0]-.35,[980,470,820],[330,0,30],720,33),K(S[1]+.15,[1010,460,820],[350,0,40],720,33),
 K(S[1]+2.4,[1190,120,560],[800,6,110],420,34),K(E[1]-.4,[1150,96,500],[790,8,90],420,34),K(S[2]+.25,[1130,170,150],[830,8,-170],330,36),K(S[2]+2.6,[1010,150,190],[720,6,-60],380,36),
 K(S[3]+.1,[880,120,250],[610,4,0],380,36),K(E[3]-.1,[430,96,270],[215,16,-4],330,36),K(S[4]+.1,[352,64,176],[165,34,2],260,36),K(E[4]+.1,[330,72,190],[150,28,2],260,36),
 K(S[5]+2.3,[690,235,640],[250,6,10],600,33),K(E[5]-.7,[800,250,650],[285,0,10],640,34),K(S[6]+1.0,[900,345,740],[325,0,25],720,35),K(DUR,[935,392,770],[325,0,25],740,35)];
function camAt(t){let i=0;while(i<CK.length-2&&t>CK[i+1][0])i++;const a=CK[i],b=CK[i+1],u=ss(a[0],b[0],t),m=(p,q)=>p.map((v,k)=>lp(v,q[k],u));return[m(a[1],b[1]),m(a[2],b[2]),lp(a[3],b[3],u),lp(a[4],b[4],u)]}
const boltM=new THREE.MeshBasicMaterial({color:0}),bolts=[[-220,-1120],[-330,-1080],[-231,-1211]].map(([x,z],b)=>{const a=[];const run=(p,n,w,sp)=>{for(let i=0;i<n;i++){const q=[p[0]+(hash(i,b+sp)-.5)*70,p[1]-(560/15),p[2]+(hash(b+sp,i)-.5)*70],v=new THREE.Vector3(q[0]-p[0],q[1]-p[1],q[2]-p[2]),L=v.length(),g=new THREE.CylinderGeometry(w,w,L,5);g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize()));g.translate((p[0]+q[0])/2,(p[1]+q[1])/2,(p[2]+q[2])/2);a.push(g);if(sp<9&&(i===5||i===8))run(q,5,w*.55,sp+10+i);p=q}};run([x,560,z],15,3.4,3);const m=new THREE.Mesh(MG(a),boltM);m.frustumCulled=false;m.visible=false;scene.add(m);return m});
const pm_=new THREE.PMREMGenerator(R),es=new THREE.Scene(),esk=sky.clone();es.add(esk);let env=null;const FLT=[S[3]+.75,S[3]+.95,S[3]+2.15];window.META={DUR,FLT};
function flash(t){let f=0;for(const a of FLT)if(t>=a)f+=Math.exp(-(t-a)*9);return Math.min(.42,f*.42)}
function update(t){U.uTime.value=t;const l=look(t),fl=flash(t);
 const br=ss(S[4]+.75,S[4]+1.5,t),p=ss(S[2]+1.9,S[2]+3.6,t)*.2+ss(S[3]-.1,E[3]+.1,t)*.8,q=ss(S[5]+2.6,E[5]-.4,t),dem=cl((t-S[2]-.1)/3),old=1-ss(S[5]+3.6,E[5]-1.2,t),md=cl((t-(E[5]-1.5))/1.9);
 setLand(p,q,0);const x0=lp(705,155,p);ancient.visible=old>.01;newer.visible=md>0;
 const lampF=l.la*.85;setCity(h=>old*((h.x>92&&Math.abs(h.y)<58)?1-.72*br:1),lampF);setOld(h=>(1-ss(h.ph*.6,h.ph*.6+.35,dem))*old,lampF*(1-dem));setWall(br,old,lampF);ancient.temple.scale.setScalar(1);ancient.temple.scale.y=Math.max(.001,old);ancient.temple.position.y=5.5;
 // army and builders
 const arr=ss(S[1]-.6,E[1]-1,t),off=(1-arr)*330,mv=arr<1&&arr>0;army.forEach((a,i)=>{const X=a[0]+off;put(armyI,i,X,gh(X,a[1])+4*cl((X-760)/200)+(mv?Math.abs(Math.sin(t*7+a[2]*6))*.7:0),a[1],(a[2]-.5)*.2,1,1,1,0,mv?Math.sin(t*7+a[2]*6)*.05:0)});armyI.instanceMatrix.needsUpdate=true;armyI.visible=t>S[1]-.8&&t<S[5]+3.4;
 wkI.visible=p>.01&&t<S[4]+.55;const wk=[];for(let i=0;i<60;i++){const u=((i/60)+t*.09)%1,sd_=i%2?-1:1,X=lp(x0+14,770,sd_>0?1-u:u),y=sd_*(7+(i*7)%10),b=Math.abs(Math.sin(t*8+i))*.8;put(wkI,i,X,4.6+b,y,sd_>0?0:Math.PI,1.05,1.05,1.05,0,Math.sin(t*8+i)*.07);wk.push([X,y])}wkI.instanceMatrix.needsUpdate=true;
 guI.visible=t>=S[4]+.55&&t<S[5]+3.4;for(let i=0;i<70;i++){const s=((t-S[4]-.55)*52),X=Math.max(120+(i%7)*7,215+Math.floor(i/5)*15+260*(1-ss(S[4]+.3,S[4]+1.3,t))*0-(t>S[4]+1.1?Math.min((t-S[4]-1.1)*46,150):0)),y=((i%5)-2)*8;put(guI,i,X,5+Math.abs(Math.sin(t*9+i))*.9,y,0,1,1,1,0,.06)}guI.instanceMatrix.needsUpdate=true;
 siege.forEach((g,i)=>{const on=t>S[3]+1.1&&t<S[5]+3.4;g.visible=on;const tx=Math.max(x0+30,208);g.position.set(tx+i*3,4.5,i?17:-17);g.scale.setScalar(.86);const f=g.fl.geometry.attributes.position;for(let k=0;k<f.count;k++)f.setZ(k,Math.sin(f.getX(k)*.5-t*8+i)*f.getX(k)*.1);f.needsUpdate=true;g.fl.geometry.computeVertexNormals()});
 const sv=t<S[5]+3.4;ships.forEach((g,i)=>{g.visible=sv;const c=1+l.ch*2.4;g.position.set(g.x+Math.sin(t*.25+i)*14,Math.sin(t*1.5+i*2)*.7*c,g.y+t*2);g.rotation.set(Math.sin(t*1.2+i)*.05*c,g.h,Math.sin(t*1.05+i*3)*.035*c);g.or.rotation.x=Math.sin(t*3+i)*.09;g.scale.setScalar(.95)});
 RB.forEach((r,i)=>{const on=r[0]>x0+2&&q<.75?1:0,k=on*(1-q*1.2)*ss(x0,x0+14,r[0]);put(rbI,i,r[0],Math.abs(r[1])>22?1.6-q*3:4.6-q*3,r[1]*half(r[0],0)/25,r[3],Math.max(.001,k*r[2]),Math.max(.001,k*r[2]),Math.max(.001,k*r[2]))});rbI.instanceMatrix.needsUpdate=true;rbI.visible=p>0&&q<.75;
 smoke.begin();glow.begin();const dust=(x,y,z,r,a,c)=>smoke.add(x,y,z,r,c[0],c[1],c[2],a);const lit=.35+.13*l.si+fl,dc=[.62*lit,.52*lit,.40*lit];
 ST.forEach((s,i)=>{const a=(t-(S[2]+.6+s[0]*(E[3]-S[2]-1.5)))/1.05,o=s[1],tx=Math.max(x0-8,176);if(a>0&&a<1){const z=Math.sin(Math.PI*a)*95+7*(1-a);put(stI,i,lp(o.x,tx,a),z,lp(o.y,s[2],a),a*7+i,s[3],s[3],s[3],a*8,a*6)}else put(stI,i,0,-90,0,0,.01,.01,.01);if(a>=1&&a<1.7){const k=(a-1)/.7;for(let m=0;m<6;m++){const h=hash(i,m);dust(tx+(h-.5)*20*k-4,3+Math.sin(Math.PI*Math.min(1,k*1.1))*(9+15*h),s[2]+(hash(m,i)-.5)*22*k,2.4+5*k,(1-k)*.75,[.72*lit,.8*lit,.86*lit])}}});stI.instanceMatrix.needsUpdate=true;stI.visible=t>S[2]&&t<E[3]+1;
 if(dem>0&&dem<1.0)oldL.forEach((o,i)=>{const k=(dem-o.ph*.6)/.42;if(k>0&&k<1)for(let m=0;m<4;m++){const h=hash(i,m+9);dust(o.x+(h-.5)*26,5+k*(12+12*h),o.y+(hash(m,i)-.5)*26,8+14*k,(1-k)*.62*Math.min(1,k*5),dc)}});
 if(mv)for(let i=0;i<60;i++){const h=hash(i,5),k=(t*.6+h)%1;dust(790+off+hash(i,2)*240,4+k*9,70+h*270,7+13*k,.17*(1-k)*Math.sin(Math.min(1,arr*6)*1.57),[.75*lit,.55*lit,.38*lit])}
 // breach
 const bt=t-S[4]-.75;dbI.visible=bt>0&&t<S[5]+3.4;if(bt>0){DB.forEach((d,i)=>{const s=Math.min(bt,2.2);let z=d[1]+d[3]*s-38*s*s,X=160+d[2]*s*1.1,y=d[0]+d[4]*s;if(z<6){z=5.5}put(dbI,i,X,z,y,d[6]*6+(z>6?s*5:0),d[5],d[5],d[5],z>6?s*6:d[6],0)});dbI.instanceMatrix.needsUpdate=true;for(let i=0;i<80;i++){const h=hash(i,31),g=hash(i,77),k=(bt-h*.35)/(1.7+g*1.5);if(k>0&&k<1){const r=Math.sqrt(k);dust(158+(h-.4)*70*r,10+g*30+r*34*h,(g-.5)*(60+70*r),10+30*r,(1-k)*.55,[dc[0]*1.25,dc[1]*1.1,dc[2]])}}}
 const fr=ss(S[4]-.1,S[4]+.8,t)*(1-ss(S[5]+1.2,S[5]+3,t));fire.intensity=fr*15000*(.85+.15*Math.sin(t*23)*Math.sin(t*17))*1;fire.position.set(140,38,10);
 if(fr>0){const F=[[118,-34],[104,26],[128,44],[84,-8],[70,48],[96,-58]];F.forEach((f,j)=>{for(let i=0;i<13;i++){const h=hash(i,j),k=(t*(1.1+h*.5)+h)%1;glow.add(f[0]+(h-.5)*15+Math.sin(t*5+i)*2,16+k*30,f[1]+(hash(j,i)-.5)*15,(8.5-6*k)*1.15,1.5,.42*(1-k*.6),.06,fr*(1-k)*.6)}for(let i=0;i<9;i++){const h=hash(i,j+20),k=(t*.32+h)%1;dust(f[0]-k*70+(h-.5)*14,36+k*125,f[1]+k*30*(h-.3),12+32*k,fr*.42*(1-k)*Math.min(1,k*6),[.10+.16*(1-k),.085+.05*(1-k),.085])}});for(let i=0;i<130;i++){const h=hash(i,61),g=hash(i,62),k=(t*(.28+.25*h)+g)%1;glow.add(100+(h-.5)*90-k*60+Math.sin(t*3+i)*5,20+k*120,(g-.5)*130+Math.sin(t*2+i*2)*6,.95,6,2.1,.4,fr*(1-k))}}
 // torches
 const tf=i=>.8+.2*Math.sin(t*19+i*5)*Math.sin(t*13+i*3);if(armyI.visible)for(let i=0;i<army.length;i+=21){const a=army[i],X=a[0]+off,e=l.la*tf(i);glow.add(X,18,a[1]+3,1.9,7,3.1,.8,e);glow.add(X,17,a[1]+3,13,.9,.34,.08,.30*e)}
 if(wkI.visible)wk.forEach((w,i)=>{if(i%4<2){const e=tf(i);glow.add(w[0],17,w[1]+(w[1]>0?3:-3),1.8,8,3.4,.9,e);glow.add(w[0],16,w[1],15,1.0,.38,.09,.36*e)}});
 if(old>.3)for(let i=0;i<44;i+=2){const w=WP[i],e=l.la*.8*tf(i)*old;if(br>.1&&w[0]>0&&Math.abs(w[1])<45)continue;glow.add(w[0]*1.035,29,w[1]*1.03,1.9,7,3,.75,e);glow.add(w[0]*1.035,29,w[1]*1.03,15,.9,.35,.08,.28*e)}
 smoke.end();glow.end();
 // modern city
 if(md>0){moI.forEach(k=>{k.L.forEach((m,i)=>put(k,i,m[0],gh(m[0],m[1])-1.4,m[1],m[3]>.5?Math.PI/2:0,1,Math.max(.001,ss(m[3]*.6,m[3]*.6+.35,md)),1));k.instanceMatrix.needsUpdate=true});TR.forEach((m,i)=>{const s=m[2]*Math.max(.001,ss(m[3]*.6,m[3]*.6+.35,md));put(trI,i,m[0],gh(m[0],m[1])-1,m[1],m[3]*6,s,s,s)});trI.instanceMatrix.needsUpdate=true;const rp=road.geometry.attributes.position;for(let i=0;i<rp.count;i++){const x=rp.getX(i);rp.setY(i,height(x,0,1,1,n2(x,0))+.9)}rp.needsUpdate=true;road.geometry.computeVertexNormals();for(let i=0;i<60;i++){const x=-90+i*17,s=i%2?1:-1,y=height(x,0,1,1,.5)+.5;put(lpI,i,x,y,s*8.5,s>0?Math.PI:0,1,md,1);put(lbI,i,x,y+9*md,s*6,0);lbI.setColorAt(i,_c.setRGB(6*l.la,3.6*l.la,1.5*l.la))}lpI.instanceMatrix.needsUpdate=lbI.instanceMatrix.needsUpdate=lbI.instanceColor.needsUpdate=true}
 U.uLamp.value=l.la*md;U.uWet.value=ss(S[3]-.8,S[3]+.8,t)*(1-ss(E[4],S[5]+2,t));
 const du=ss(2.2,3.7,t),da=1-ss(E[0]+.05,E[0]+.5,t);dsI.visible=du>0&&da>0;if(dsI.visible){for(let i=0;i<26;i++){const k=cl(du*27-i);put(dsI,i,205+i*19,2.6,62,0,Math.max(.001,k),1,Math.max(.001,k*da));const e=da*k;dsI.setColorAt(i,_c.setRGB(4.2*e,2.9*e,1.4*e))}dsI.instanceMatrix.needsUpdate=dsI.instanceColor.needsUpdate=true}road.visible=lpI.visible=lbI.visible=md>.12;
 bolts.forEach((m,i)=>{const d=t-FLT[i];m.visible=d>=0&&d<.3});boltM.color.setRGB(40*fl,48*fl,72*fl);
 // light
 const az=l.az*Math.PI/180,el=l.el*Math.PI/180;SKU.sd.value.set(Math.cos(az)*Math.cos(el),Math.sin(el),Math.sin(az)*Math.cos(el));SKU.sc.value.copy(l.sc).multiplyScalar(l.si/4);SKU.top.value.copy(l.top);SKU.hor.value.copy(l.hor);SKU.cl.value=l.cl;SKU.t.value=t+cl(t-S[5]-2,0,5)*9;SKU.fl.value=fl;
 const[cp,ct,sp,fv]=camAt(t);const kx=(t>S[4]+.75&&t<S[4]+2)?(1-ss(S[4]+.75,S[4]+2,t))*2.4:0,sway=1;cam.position.set(cp[0]+Math.sin(t*.7)*2*sway+kx*Math.sin(t*61),cp[1]+Math.sin(t*.9)*1.2+kx*Math.cos(t*53),cp[2]);cam.fov=fv;cam.near=6;cam.updateProjectionMatrix();cam.lookAt(ct[0]+kx*Math.sin(t*47),ct[1],ct[2]);cam.updateMatrixWorld();
 sun.color.copy(l.sc);sun.intensity=l.si;sun.target.position.set(...ct);sun.position.copy(sun.target.position).addScaledVector(SKU.sd.value,1500);const s=sun.shadow.camera;s.left=s.bottom=-sp;s.right=s.top=sp;s.near=200;s.far=3200;s.updateProjectionMatrix();sun.target.updateMatrixWorld();
 hemi.color.copy(l.top).lerp(l.hor,.45);hemi.groundColor.copy(l.hor).multiplyScalar(.45);hemi.intensity=l.am*.75;bolt.intensity=fl*4.5;scene.environmentIntensity=l.am*.85;
 WU.t.value=t;WU.rain.value=l.ra;WU.chop.value=l.ch;WU.amb.value=.12+.5*l.am*(l.hor.r+l.hor.g+l.hor.b)/3+.07*l.si;const dy=ss(E[5]-1,S[6]+.8,t);WU.deep.value.copy(C('#0a3d52')).lerp(C('#0e6a92'),dy);WU.shal.value.copy(C('#2f8f8a')).lerp(C('#4fd0c4'),dy);
 rain.visible=l.ra>.01;RU.t.value=t;RU.a.value=l.ra;RU.cp.value.copy(cam.position).addScaledVector(cam.getWorldDirection(new THREE.Vector3()),190);
 Object.assign(FU.fc,{});FU.fc.value.copy(l.fc);FU.dn.value=l.dn;FU.hz.value=l.hz;FU.fh.value=l.fh;FU.cv.value=l.cv;FU.t.value=t;FU.fp.value.copy(fire.position);FU.fi.value=fr*.55;
 GU.ex.value=l.ex*(1+fl*.25);GU.sh.value.setRGB(l.sh.x,l.sh.y,l.sh.z);GU.hi.value.setRGB(l.hi.x,l.hi.y,l.hi.z);GU.sa.value=l.sa;GU.co.value=l.co;GU.t.value=t%1}
function reflect(){vcam.copy(cam);const d=cam.getWorldDirection(new THREE.Vector3()),p=cam.position;vcam.position.set(p.x,-p.y,p.z);vcam.up.set(0,-1,0);vcam.lookAt(p.x+d.x*100,-(p.y+d.y*100),p.z+d.z*100);vcam.updateMatrixWorld();vcam.projectionMatrix.copy(cam.projectionMatrix);
 texM.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(vcam.projectionMatrix).multiply(vcam.matrixWorldInverse);
 water.visible=false;const rv=rain.visible;rain.visible=false;R.clippingPlanes=[new THREE.Plane(new THREE.Vector3(0,1,0),-.3)];R.setRenderTarget(refl);R.render(scene,vcam);R.clippingPlanes=[];water.visible=true;rain.visible=rv}
let fc=0;window.draw=t=>{update(t);if(fc++%8==0){const o=env;env=pm_.fromScene(es,0,1,9000,{size:64});scene.environment=env.texture;o&&o.dispose()}
 R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;reflect();R.setRenderTarget(rt);R.render(scene,cam);
 FU.sm.value=sun.shadow.map.texture;FU.sM.value.copy(sun.shadow.matrix);FU.cp.value.copy(cam.position);FU.iv.value.copy(cam.matrixWorld).multiply(cam.projectionMatrixInverse);
 pass(fogM,frt);const b=(s,d,x,y)=>{blM.uniforms.a.value=s.texture;blM.uniforms.d.value.set(x/s.width,y/s.height);pass(blM,d)};b(frt,frt2,1,0);b(frt2,frt,0,1);pass(mxM,hdr);pass(brM,BL[0][1]);b(BL[0][1],BL[0][0],1,0);b(BL[0][0],BL[0][1],0,1);b(BL[0][1],BL[0][0],0,.01);for(let i=1;i<6;i++){b(BL[i-1][0],BL[i][1],1,0);b(BL[i][1],BL[i][0],0,1)}
 pass(grM,null)};
window.shot=(t,q=.96)=>{draw(t);return R.domElement.toDataURL('image/jpeg',q)};window.READY=1;
