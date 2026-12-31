import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const Q=new URLSearchParams(location.search),W=+(Q.get('w')||1920),H=+(Q.get('h')||1080);
const T=await (await fetch('timing.json')).json(),A=T.map(a=>a.a),Be=T.map(a=>a.b),DUR=Be[Be.length-1]+2.4;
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
function setWall(br,al,lf){for(let i=0;i<44;i++){const a=WP[i],b=WP[(i+1)%44],mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,an=Math.atan2(b[1]-a[1],b[0]-a[0]),L=Math.hypot(b[0]-a[0],b[1]-a[1]),hit=i>=7&&i<=9,f=(hit?1-.84*br:1)*al;for(const k of[wallI,slitI])put(k,i,mx,5-(hit?br*4:0),my,-an+Math.PI,L/30.5*1.02,Math.max(.001,f),1,hit?br*.3:0,hit?br*.05*Math.sin(i):0)}
 for(let i=0;i<11;i++){const a=WP[(i*4+2)%44],an=Math.atan2(a[1],a[0]);for(const k of[twI,twLi])put(k,i,a[0],4.5,a[1],-an,1,Math.max(.001,al),1);twLi.setColorAt(i,_c.setRGB(3*lf,1.3*lf,.38*lf))}
 for(const k of[wallI,slitI,twI,twLi])k.instanceMatrix.needsUpdate=true;twLi.instanceColor.needsUpdate=true}
// ---------- people: posed bodies from tools/human.py, blended between key poses on the graphics card
const PJ=await(await fetch('people.json')).json(),PB=await(await fetch('people.bin')).arrayBuffer();
const PGL=`attribute float iPh,iT;uniform sampler2D tP,tN;uniform float uK;uniform int uV;
vec4 fetchV(sampler2D s,int k){int i=gl_VertexID+k*uV;return texelFetch(s,ivec2(i%2048,i/2048),0);}
void pose(out vec3 p,out vec3 n){float f=fract(iPh)*uK;int a=int(f),b=(a+1)%int(uK);f=fract(f);p=mix(fetchV(tP,a).xyz,fetchV(tP,b).xyz,f);n=normalize(mix(fetchV(tN,a).xyz,fetchV(tN,b).xyz,f)*2.-1.);}
`;
class Crowd{constructor(name,cap){const e=PJ[name];if(!e)throw Error(name);const g=new THREE.BufferGeometry(),n=e.n,F=e.k,src=new Float32Array(PB,e.p,n*F*3),ns=new Int8Array(PB,e.nr,n*F*3),hh=Math.ceil(n*F/2048),pd=new Float32Array(2048*hh*4),nd=new Uint8Array(2048*hh*4);
  for(let i=0;i<n*F;i++)for(let k=0;k<3;k++){pd[i*4+k]=src[i*3+k];nd[i*4+k]=ns[i*3+k]+127}
  const mk=(d,ty)=>{const t=new THREE.DataTexture(d,2048,hh,THREE.RGBAFormat,ty);t.needsUpdate=true;return t};const u={tP:{value:mk(pd,THREE.FloatType)},tN:{value:mk(nd,THREE.UnsignedByteType)},uK:{value:F},uV:{value:n}};
  g.setAttribute('position',new THREE.BufferAttribute(src.slice(0,n*3),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('color',new THREE.BufferAttribute(new Uint8Array(PB,e.c,n*3),3,true));g.setAttribute('rm',new THREE.BufferAttribute(new Uint8Array(PB,e.r,n*2),2,true));g.setIndex(new THREE.BufferAttribute(new Uint32Array(PB,e.i,e.t*3),1));
  this.ph=new THREE.InstancedBufferAttribute(new Float32Array(cap),1);this.ti=new THREE.InstancedBufferAttribute(new Float32Array(cap),1);g.setAttribute('iPh',this.ph);g.setAttribute('iT',this.ti);
  const m=new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,roughness:1,metalness:1});
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,u,U);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 rm;varying vec2 vRM;varying vec3 vOP;varying float vT;\n'+PGL).replace('#include <beginnormal_vertex>','vec3 pp_,objectNormal;pose(pp_,objectNormal);').replace('#include <begin_vertex>','vec3 transformed=pp_;vRM=rm;vOP=pp_;vT=iT;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec2 vRM;varying vec3 vOP;varying float vT;uniform float uWet;
float hq(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float nq(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hq(i),hq(i+vec3(1,0,0)),f.x),mix(hq(i+vec3(0,1,0)),hq(i+vec3(1,1,0)),f.x),f.y),mix(mix(hq(i+vec3(0,0,1)),hq(i+vec3(1,0,1)),f.x),mix(hq(i+vec3(0,1,1)),hq(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(clamp(vRM.x+.16*(nq(vOP*3.)-.4),.16,1.),.38,uWet*.5*(1.-vRM.y));').replace('#include <metalnessmap_fragment>','float metalnessFactor=vRM.y*.92;')
   .replace('#include <color_fragment>','float w_=nq(vOP*2.1)*.5+nq(vOP*6.3)*.3+nq(vOP*17.)*.2;diffuseColor.rgb*=vColor*vColor*(.70+.5*w_)*(.86+.28*vT);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.20,.145,.09),.55*smoothstep(3.6,.0,vOP.y)*(.4+.8*w_)*(1.-vRM.y*.6));diffuseColor.rgb*=1.-.35*uWet*(1.-vRM.y);')};
  m.customProgramCacheKey=()=>'crowd';
  const d=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});d.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+PGL).replace('#include <begin_vertex>','vec3 transformed,nn_;pose(transformed,nn_);')};d.customProgramCacheKey=()=>'crowdD';
  this.m=inst(g,m,cap);this.m.customDepthMaterial=d;this.cap=cap;this.i=0}
 add(x,y,z,ry,ph,s,rx,rz,t){if(this.i>=this.cap)return false;put(this.m,this.i,x,y,z,ry,s,s,s,rx,rz);this.ph.array[this.i]=ph;this.ti.array[this.i]=t;this.i++;return true}
 end(){this.m.count=this.i;this.m.visible=this.i>0;if(this.i){this.m.instanceMatrix.needsUpdate=this.ph.needsUpdate=this.ti.needsUpdate=true}this.i=0}}
const CAP={march:[46,1000],carry:[30,140],run:[34,120],row:[40,260],guard0:[44,330],tyr0:[14,30],tyr1:[14,30],tyr2:[14,30],tyr3:[14,30],arch0:[18,40],alex:[2],alexp:[2],alexr:[2],alexw:[2],herald0:[4],fall0:[4]},CR={};
for(const k in CAP)CR[k]=CAP[k].map((c,i)=>new Crowd(k+(i?'_f':''),c));
let nearD=95;function man(k,x,y,z,ry,ph=0,s=1,rx=0,rz=0){const c=CR[k],d=Math.hypot(x-cam.position.x,y+5-cam.position.y,z-cam.position.z)*(cam.fov/32)/s,t=hash(Math.round(x*3+z*7+ph*0),k.length*7);if(c.length>1&&d>nearD){c[1].add(x,y,z,ry,ph,s,rx,rz,.5);return}if(!c[0].add(x,y,z,ry,ph,s,rx,rz,.5)&&c[1])c[1].add(x,y,z,ry,ph,s,rx,rz,.5)}

// siege towers
{}const siege=[];for(let s=0;s<2;s++){const g=new THREE.Group(),a=[],w=[];[[27,30,0],[23,28,30],[19,24,58]].forEach(([k,h,y])=>{a.push(B(k,h,k,0,y,0),B(k+3,1.6,k+3,0,y+h-1,0));for(const sx of[-1,1])for(const sz of[-1,1])w.push(B(2,h,2,sx*k/2,y,sz*k/2));for(const sz of[-1,1]){const d=B(1.3,h*1.05,1,0,y,sz*(k/2+.4));d.rotateZ(0);w.push(d);const e=new THREE.BoxGeometry(1.2,Math.hypot(h,k)*.92,.9);e.rotateZ(.72);e.translate(0,y+h/2,sz*(k/2+.5));w.push(e)}});
 for(const x of[-9,9])for(const z of[-14,14]){const c=Cy(4.5,4.5,2.6,14);c.rotateX(Math.PI/2);c.translate(x,3,z);w.push(c)}for(let i=0;i<4;i++)w.push(B(2.6,3.4,2.6,-7.5+i*5,82,-8.4),B(2.6,3.4,2.6,-7.5+i*5,82,8.4));w.push(Cy(.4,.4,22,6,0,82,0));
 const m1=new THREE.Mesh(MG(a),M.wood),m2=new THREE.Mesh(MG(w),mat('wood',1/5,{color:0x6d4526})),m3=new THREE.Mesh(MG([[0,20],[30,18],[58,14]].flatMap(([y,k])=>[B(.5,7,4.4,-(k/2+4),y+13,0),B(4.4,7,.5,0,y+13,k/2+4)])),dark);const fg=new THREE.PlaneGeometry(15,8,10,3);fg.translate(7.5,0,0);const fl=new THREE.Mesh(fg,new THREE.MeshStandardMaterial({color:0xb01c14,side:2,roughness:.8}));fl.position.set(0,99,0);g.add(m1,m2,m3,fl);g.fl=fl;g.traverse(o=>{o.castShadow=o.receiveShadow=true});ancient.add(g);siege.push(g)}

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
const smoke=sprites(1500,false),glow=sprites(1700,true);
// ---------- ships, many at once
const SN=230,SH=(()=>{const L=54,hg=new THREE.BoxGeometry(L,7,10,28,4,5),p=hg.attributes.position;for(let i=0;i<p.count;i++){const u=p.getX(i)/L*2,v=p.getY(i)/3.5,k=Math.sqrt(Math.max(0,1-Math.pow(Math.abs(u),2.6)));p.setZ(i,p.getZ(i)*k*(.62+.38*v));p.setY(i,p.getY(i)+Math.pow(Math.abs(u),3)*(u<0?11:5)+2.4)}hg.computeVertexNormals();
 const st=[];for(let i=0;i<9;i++){const a=i/8*1.9;st.push(new THREE.BoxGeometry(3.4,1.1,1.3).rotateZ(-1.2-a*.9).translate(-26.5-Math.sin(a)*2.6+a*1.6,16+Math.sin(a)*5.5,0))}
 const wl=[B(50,.8,.7,0,5.6,4.9),B(50,.8,.7,0,5.6,-4.9)].map(g=>{const q=g.attributes.position;for(let i=0;i<q.count;i++){const u=Math.abs(q.getX(i)/27);q.setY(i,q.getY(i)+u*u*u*4)}return g});
 const w=[Cy(.6,.85,40,8,0,4,0),B(.9,.9,30,0,38.5,0),...st,...wl];for(let i=0;i<14;i++)w.push(B(2,.5,8.6,-18+i*2.8,5,0));
 const sp=new THREE.PlaneGeometry(28,25,14,12),q=sp.attributes.position;for(let i=0;i<q.count;i++)q.setZ(i,7*Math.cos(q.getX(i)/28*Math.PI)*Math.cos(q.getY(i)/30*Math.PI));sp.rotateY(Math.PI/2);sp.translate(1,25.5,0);sp.computeVertexNormals();
 const oa=[];for(let i=0;i<15;i++)for(const s of[-1,1])oa.push(new THREE.BoxGeometry(.42,.42,15).rotateX(s*.40).translate(-19+i*2.8,1.4,s*10),new THREE.BoxGeometry(1.1,.18,3).rotateX(s*.40).translate(-19+i*2.8,-1.6,s*17));
 const sd=[];for(let i=0;i<9;i++)for(const s of[-1,1])sd.push(Cy(1.55,1.55,.4,14).rotateX(Math.PI/2).translate(-15+i*3.7,6.3,s*5.4));const bz=[...sd,new THREE.ConeGeometry(1.2,7,6).rotateZ(-Math.PI/2).translate(29,1.2,0)];
 return{hull:inst(hg,mat('wood',1/7,{color:0x86502e}),SN),mast:inst(MG(w),M.wood,SN),sail:inst(sp,new THREE.MeshStandardMaterial({color:0xffffff,side:2,roughness:.85}),SN),oar:inst(MG(oa),new THREE.MeshStandardMaterial({color:0xcaa873,roughness:.8}),SN),brz:inst(MG(bz),new THREE.MeshStandardMaterial({color:0xc08a3c,roughness:.38,metalness:.85}),SN)}})();
for(let i=0;i<SN;i++)SH.sail.setColorAt(i,new THREE.Color(1,1,1));
const SC={tyr:new THREE.Color('#5c1c78'),red:new THREE.Color('#a3261c'),lin:new THREE.Color('#e6d6b0'),och:new THREE.Color('#c98a34')};let sn=0,sl=0;
function ship(x,z,hd,t,{s=1,sail='lin',crew=0,seed=0,ch=1,sails=1,oars=1}={}){if(sn>=SN)return;const c=1+ch,y=Math.sin(t*1.5+seed*2)*.8*c,rx=Math.sin(t*1.05+seed*3)*.035*c,rz=Math.sin(t*1.2+seed)*.045*c;put(SH.hull,sn,x,y,z,hd,s,s,s,rx,rz);put(SH.mast,sn,x,y,z,hd,s,s,s,rx,rz);put(SH.brz,sn,x,y,z,hd,s,s,s,rx,rz);
 const o=t*2.3+seed;put(SH.oar,sn,x+Math.cos(hd)*Math.cos(o)*1.6*s,y+Math.max(0,Math.sin(o))*1.6*s,z-Math.sin(hd)*Math.cos(o)*1.6*s,hd,oars?s:.001,s,s,rx,rz);if(sails>0){put(SH.sail,sl,x,y+38.4*s*(1-sails),z,hd,sails<.3?s*.3:s,s*sails,s,rx,rz);SH.sail.setColorAt(sl,SC[sail]);sl++}
 sn++;const C=Math.cos(hd),S_=Math.sin(hd),at=(a,b)=>[x+a*C*s+b*S_*s,z-a*S_*s+b*C*s];if(crew&&Math.hypot(x-cam.position.x,z-cam.position.z)<420){for(let i=0;i<7;i++)for(const b of[-2.7,2.7]){const[X,Z]=at(-15+i*4.6,b);man('row',X,y+3.4*s,Z,hd+Math.PI,(o/6.283+.25)%1,.56*s,0,0)}for(let i=0;i<crew;i++){const[X,Z]=at(16-i*3.1,(i%2)*3-1.5);man('guard0',X,y+(6+.5*(i<2))*s,Z,hd,0,.62*s)}}
 if(oars&&ch<3&&Math.hypot(x-cam.position.x,z-cam.position.z)<600)for(let i=0;i<4;i++){const k=(t*.5+i/4)%1,[X,Z]=at(26-k*52,(i%2?1:-1)*(4+k*7));smoke.add(X,1.2,Z,3+5*k,.75*litW,.82*litW,.86*litW,.22*(1-k))}}
let litW=.6;function shipsEnd(){for(const k in SH){const n=k==='sail'?sl:sn;SH[k].count=n;SH[k].visible=n>0;SH[k].instanceMatrix.needsUpdate=true}SH.sail.instanceColor.needsUpdate=true;sn=sl=0}
// covered ram, barrels, tents, arrows, cars
const rigG=MG([prism(9,5,30,0,13,0).rotateY(Math.PI/2),...[-12,-4,4,12].flatMap(x=>[B(.9,8,.9,x,5.5,3.8),B(.9,8,.9,x,5.5,-3.8)])]),rigI=inst(rigG,mat('wood',1/6,{color:0x8a5a38}),8),beamI=inst(MG([new THREE.CylinderGeometry(1.1,1.1,34,10).rotateZ(Math.PI/2)]),M.wood,8),rhI=inst(MG([new THREE.CylinderGeometry(1.7,1.3,4,10).rotateZ(Math.PI/2)]),new THREE.MeshStandardMaterial({color:0x9a9186,roughness:.35,metalness:.9}),8);
const barG=MG([Cy(1.5,1.5,4,12),Cy(1.7,1.7,.5,12,0,.7,0),Cy(1.7,1.7,.5,12,0,2.8,0)]),barI=inst(barG,mat('wood',1/3,{color:0x5e3c24}),16),logI=inst(new THREE.CylinderGeometry(.55,.6,11,7).rotateX(Math.PI/2),mat('wood',1/4,{color:0xa27748}),40);
const TN=[];for(let i=0;i<76;i++)TN.push([ru(752,900),(i%2?1:-1)*ru(26,330),ru(.8,1.15),pick(['#e9dcc0','#d8c39c','#c9b48e','#a8463a']),ru(-.3,.3)]);const tentI=inst(MG([prism(17,13,22,0,0,0),B(.8,14.5,.8,0,0,11.4),B(.8,14.5,.8,0,0,-11.4)]),M.plaster,TN.length);TN.forEach((q,i)=>tentI.setColorAt(i,new THREE.Color(q[3])));
const arG=MG([B(6.4,.16,.16),B(1.5,.7,.06,-2.6,-.25,0),B(1.5,.06,.7,-2.6,.05,0),new THREE.ConeGeometry(.28,1.2,5).rotateZ(-Math.PI/2).translate(3.6,.08,0)]),arI=inst(arG,new THREE.MeshStandardMaterial({color:0x4a3322,roughness:.8}),420);const AR=[];for(let i=0;i<420;i++)AR.push([rnd(),rnd(),rnd(),rnd()]);
const carG=MG([tint(B(9,2.4,4.2,0,.9,0),'#ffffff'),tint(B(5,2,3.7,-.4,3.2,0),'#1a2026'),...[[-2.8,2],[2.8,2],[-2.8,-2],[2.8,-2]].map(([x,z])=>tint(Cy(1,1,.7,10).rotateX(Math.PI/2).translate(x,1,z),'#111111'))]),carI=inst(carG,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.3,metalness:.35}),64,newer);for(let i=0;i<64;i++)carI.setColorAt(i,new THREE.Color(pick(['#e8e8e6','#8d1f1c','#26303c','#c9ccd0','#e2b23c','#3c5a78','#f1f1ee'])));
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
// ---------- cues
const FLT=[A[14]+3.0,A[14]+3.35,A[14]+4.7,A[16]+.35,A[16]+3.1];window.META={DUR,FLT};
const X0=(p)=>lp(705,155,p),BI=8.5/44*TAU,B0=[(WP[8][0]+WP[9][0])/2,(WP[8][1]+WP[9][1])/2],BN=(()=>{const dx=WP[9][0]-WP[8][0],dz=WP[9][1]-WP[8][1],l=Math.hypot(dx,dz);return[dz/l,-dx/l]})(),BT=[-BN[1],BN[0]],bp=(n,t)=>[B0[0]+BN[0]*n+BT[0]*t,B0[1]+BN[1]*n+BT[1]*t];
// a point on top of the wall, u in wall segments (0 faces the coast), d outwards
const wp=(u,d=0)=>{const i=((Math.floor(u)%44)+44)%44,f=u-Math.floor(u),a=WP[i],b=WP[(i+1)%44],dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz),n=[dz/l,-dx/l];return[a[0]+dx*f+n[0]*d,a[1]+dz*f+n[1]*d,Math.atan2(-n[1],n[0])]};const WT=38.9;
// ---------- looks
const Lk=(az,el,sc,si,top,hor,am,fc,dn,hz,fh,cl,ex,la,ra,ch,sh,hi,sa,co,cv)=>({az,el,sc:C(sc),si,top:C(top),hor:C(hor),am,fc:C(fc),dn,hz,fh,cl,ex,la,ra,ch,sh:new THREE.Vector3(...sh),hi:new THREE.Vector3(...hi),sa,co,cv});
const LOOK={
 gold:Lk(150,11,'#ffb272',3.9,'#2f5590','#e59a6c',.80,'#a87a72',.0010,.07,22,.35,1.06,.9,0,0,[-.012,.004,.03],[.03,.012,-.02],1.14,1.08,0),
 now:Lk(38,11,'#ffbe84',3.7,'#336fb0','#f0b082',.85,'#a88a84',.0009,.06,24,.3,1.02,1.0,0,0,[-.012,.004,.028],[.03,.012,-.018],1.18,1.07,0),
 night:Lk(40,3.5,'#ff9a62',1.7,'#22407a','#d98a72',.80,'#7d6a80',.0012,.09,24,.4,1.12,1.6,0,0,[-.012,.002,.034],[.03,.012,-.014],1.16,1.08,0),
 day:Lk(128,24,'#ffdcae',3.9,'#3a6ea8','#dcc3a4',.85,'#b09a88',.0010,.06,24,.35,1.0,.15,0,.05,[-.010,.004,.022],[.022,.010,-.012],1.14,1.09,0),
 low:Lk(162,9,'#ffa662',3.9,'#2e4d80','#df9068',.80,'#a07478',.0014,.085,24,.45,1.06,.9,0,.05,[-.012,.004,.03],[.03,.012,-.02],1.14,1.08,.02),
 heat:Lk(60,30,'#ffe0b4',3.8,'#4377ab','#d8c4a6',.85,'#b7a48e',.0012,.08,26,.4,1.0,.1,0,.1,[-.010,.004,.02],[.02,.010,-.010],1.12,1.10,.02),
 grey:Lk(130,20,'#c9b6a0',2.2,'#3a4660','#8d8785',1.0,'#6d6c74',.0014,.18,36,.85,1.14,.9,0,.45,[-.012,.004,.028],[.012,.008,0],1.0,1.09,.04),
 dusk:Lk(150,9,'#ffae76',3.5,'#2f4a7c','#d8937a',.85,'#94747a',.0012,.09,26,.5,1.12,1.1,0,.15,[-.012,.004,.030],[.026,.012,-.016],1.06,1.08,.02),
 face:Lk(38,24,'#ffdfb4',3.7,'#3a6ea8','#dcc3a4',.85,'#b09a88',.0010,.06,24,.35,1.0,.15,0,.05,[-.010,.004,.022],[.022,.010,-.012],1.12,1.09,0),
 dark:Lk(150,8,'#ffa070',1.7,'#22305a','#84606c',1.15,'#58485a',.0014,.13,30,.7,1.28,1.6,0,.25,[-.012,.002,.036],[.03,.008,-.014],1.10,1.10,.04),
 storm:Lk(120,30,'#93a8cc',1.25,'#141c2c','#36435a',.95,'#2f3b50',.0018,.34,50,1,1.42,1.5,1,1,[-.014,.004,.036],[.01,.008,.004],.95,1.10,.1),
 rain:Lk(200,18,'#b9b6c4',1.7,'#202a3c','#525c6e',1.0,'#465063',.0016,.24,40,1,1.34,1.2,.75,.5,[-.014,.004,.034],[.014,.008,0],.98,1.10,.06),
 mist:Lk(60,14,'#ffe2c4',2.4,'#7f93a8','#cdbfb4',.95,'#a7a3a6',.0062,.26,34,.6,1.04,.3,0,.05,[-.006,.002,.018],[.014,.008,0],1.0,1.06,.10),
 dawn:Lk(92,4.5,'#ffa468',3.7,'#4d6c98','#f0a77c',.82,'#c08a78',.0030,.13,20,.4,1.05,.6,0,.05,[-.012,.003,.03],[.034,.012,-.02],1.16,1.08,.04),
 morn:Lk(70,13,'#ffc48c',3.9,'#3a6ea6','#e6b48e',.84,'#ab8f88',.0010,.07,22,.3,1.02,.3,0,.1,[-.012,.004,.028],[.028,.012,-.016],1.17,1.08,0),
 red:Lk(176,4.5,'#ff7a3e',3.4,'#2b2f55','#c9624c',.78,'#8a5a5c',.0016,.13,34,.7,1.12,1.5,0,.05,[-.010,.0,.034],[.036,.008,-.02],1.12,1.10,.04),
 calm:Lk(168,7,'#ffa870',3.3,'#3c5686','#dd9a80',.85,'#a07f84',.0018,.10,24,.35,1.06,.2,0,0,[-.012,.003,.03],[.028,.010,-.016],1.10,1.07,.04)};
const mixL=(a,b,u)=>{const o={};for(const k in a)o[k]=a[k].clone?a[k].clone().lerp(b[k],u):lp(a[k],b[k],u);return o};
// ---------- shots: start, camera and target in, camera and target out, lens in/out, shadow span, look in/out, near plane, days that pass
const b8=bp(120,64),b9=bp(96,40),c1=bp(-17,-9),c2=bp(-46,-7),ct=bp(30,2),ct2=bp(0,1),r1=bp(118,-150),r2=bp(96,-70),rt1=bp(24,30),v1=bp(0,0);
const SHOTS=[
 [0,[712,58,0],[480,8,0],[556,15,0],[300,13,0],42,42,220,'night','night',3],
 [Be[0]+.45,[556,15,0],[300,13,0],[760,330,620],[300,0,10],42,34,560,'night','now',4],
 [A[1]+3.6,[760,330,620],[300,0,10],[430,46,330],[60,26,10],34,34,430,'now','gold',4],
 [A[2]-.45,[372,8,300],[120,30,20],[284,13,120],[120,36,-10],36,36,300,'low','low',4],
 [A[2]+5.0,[470,104,440],[20,22,10],[372,74,470],[10,28,0],33,33,360,'gold','gold',4,2],
 [A[3]-.45,[744,15.5,146],[800,13.4,146],[720.5,14.6,146],[780,13,146],30,30,130,'low','low',2],
 [A[4]-.4,[215,50,-20],[163,43,-9],[207,46,-26],[163,43,-9],30,28,60,'face','face',2],
 [A[4]+2.62,[268,9,-62],[178,30,-12],[262,8,-58],[190,20,-12],40,40,120,'face','face',2],
 [A[5]-.5,[693,13.5,39],[712,13.6,29],[698,15.5,12],[712,13.6,29],27,30,46,'low','low',1.5],
 [A[5]+3.7,[733,18.5,45],[640,14.5,8],[723.5,15.8,34.5],[600,16.5,6],34,29,90,'low','low',1.5],
 [A[7]-.45,[768,23,58],[718,10.5,12],[760,20.5,53],[714,11.5,11],34,32,60,'gold','gold',1.5],
 [A[7]+2.05,[760,92,170],[430,4,0],[735,120,190],[400,4,0],36,36,330,'gold','gold',4],
 [A[8]-.45,[1120,120,120],[840,10,-170],[1000,116,150],[700,6,-60],34,36,360,'heat','heat',4],
 [A[9]-.2,[196,47,18],[162,44,-2],[190,45.5,-16],[162,44,0],30,28,60,'face','face',2],
 [A[9]+3.1,[571,12,32],[606,10,0],[584,13,30],[612,10,-2],32,32,80,'heat','heat',2],
 [A[10]-.2,[640,150,300],[420,0,0],[520,170,300],[330,0,0],34,34,360,'day','day',4,1.5],
 [A[11]-.2,[143,50,27],[230,34,-2],[150,50,22],[260,20,0],40,40,150,'dusk','dusk',2],
 [A[11]+1.75,[186,58,26],[300,8,0],[268,24,32],[302,8,0],38,36,150,'dusk','dusk',2],
 [A[12]-.25,[452,13,122],[398,41,0],[388,17,114],[332,43,0],48,48,190,'low','dusk',2],
 [A[12]+5.2,[178,50,96],[312,42,0],[190,54,66],[318,43,0],44,42,170,'dusk','dusk',2],
 [A[13]-.4,[262,15,158],[226,10,112],[254,19,152],[226,13,112],30,30,80,'dark','dark',2],
 [A[13]+3.7,[168,30,150],[270,24,60],[196,34,120],[300,30,14],36,36,190,'dark','dark',2],
 [A[14]-.55,[236,20,112],[318,46,0],[250,24,104],[318,44,0],36,34,190,'dark','dark',2],
 [A[14]+2.3,[560,74,210],[350,16,0],[520,60,190],[370,8,0],36,36,280,'storm','storm',4],
 [A[15]-.35,[606,34,66],[400,10,0],[572,36,52],[360,16,0],33,30,260,'grey','grey',3],
 [A[16]-.35,[481,13.4,9],[500,13.6,1],[483,14.6,-7],[500,13.8,1],27,25,50,'rain','rain',1.5],
 [A[16]+3.0,[521,19,17],[440,10,-6],[529,25,20],[400,8,-8],34,36,140,'rain','rain',1.5],
 [A[17]-.45,[148,51.5,34],[300,28,-26],[143,52,26],[300,28,-26],38,38,110,'mist','mist',2],
 [A[18]-.55,[20,44,330],[56,34,900],[40,66,372],[56,30,900],32,30,420,'dawn','dawn',2],
 [A[19]-.2,[96,24,700],[30,14,640],[70,20,590],[6,12,560],38,38,190,'dawn','morn',2],
 [A[20]-.45,[560,330,560],[20,0,20],[330,420,620],[10,0,10],36,36,520,'morn','morn',4],
 [A[21]-.45,[800,96,250],[470,4,0],[640,70,190],[360,10,0],36,36,330,'heat','heat',4],
 [A[21]+2.75,[r1[0],26,r1[1]],[rt1[0],22,rt1[1]],[r2[0],20,r2[1]],[rt1[0],20,rt1[1]],38,36,190,'heat','heat',2],
 [A[22]-.3,[b8[0],24,b8[1]],[v1[0],24,v1[1]],[b9[0],18,b9[1]],[v1[0],22,v1[1]],36,36,170,'dusk','dusk',2],
 [A[23]-.5,[c1[0],22,c1[1]],[ct[0],13,ct[1]],[c2[0],20,c2[1]],[ct2[0],13,ct2[1]],38,38,80,'dusk','dusk',1.5],
 [A[24]-.3,[330,110,500],[20,30,30],[420,170,560],[10,34,10],36,38,430,'red','red',4],
 [A[25]-.5,[690,13,42],[400,10,-6],[600,20,30],[260,14,-4],36,34,260,'calm','calm',2],
 [A[26]-.45,[760,215,560],[330,4,0],[690,240,600],[300,4,0],35,35,520,'gold','day',4,3],
 [A[27]-.25,[690,240,600],[300,4,0],[590,120,330],[250,6,0],35,37,420,'day','morn',4],
 [A[28]-.5,[590,120,330],[250,6,0],[760,250,560],[300,6,10],37,36,520,'morn','now',4],
 [A[28]+3.5,[668,24,0],[430,10,0],[508,17.5,0],[290,11,0],42,42,220,'now','night',3],
 [A[29]-.45,[560,70,150],[300,8,0],[945,400,780],[325,0,25],38,35,620,'now','now',4]];
SHOTS.forEach((s,i)=>s.end=i+1<SHOTS.length?SHOTS[i+1][0]:DUR);
const CONT={1:1,38:1};let curShot=-1;
function shotAt(t){let i=0;while(i<SHOTS.length-1&&t>=SHOTS[i+1][0])i++;return i}
const boltM=new THREE.MeshBasicMaterial({color:0}),bolts=[[-140,-420],[60,-520],[-260,-380],[-420,-240],[-380,120]].map(([x,z],b)=>{const a=[];const run=(p,n,w,sp)=>{for(let i=0;i<n;i++){const q=[p[0]+(hash(i,b+sp)-.5)*70,p[1]-(560/15),p[2]+(hash(b+sp,i)-.5)*70],v=new THREE.Vector3(q[0]-p[0],q[1]-p[1],q[2]-p[2]),L=v.length(),g=new THREE.CylinderGeometry(w,w,L,5);g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize()));g.translate((p[0]+q[0])/2,(p[1]+q[1])/2,(p[2]+q[2])/2);a.push(g);if(sp<9&&(i===5||i===8))run(q,5,w*.55,sp+10+i);p=q}};run([x,560,z],15,2.4,3);const m=new THREE.Mesh(MG(a),boltM);m.frustumCulled=false;m.visible=false;scene.add(m);return m});
const _v=new THREE.Vector3(),pm_=new THREE.PMREMGenerator(R),es=new THREE.Scene(),esk=sky.clone();es.add(esk);let env=null;
function flash(t){let f=0;for(const a of FLT)if(t>=a)f+=Math.exp(-(t-a)*9);return Math.min(.42,f*.42)}
const win_=(a,b,t,f=.01)=>t>=a&&t<b?1:0,key=(t,...k)=>{let v=k[0][1];for(let i=0;i<k.length-1;i++)if(t>=k[i][0])v=lp(k[i][1],k[i+1][1],ss(k[i][0],k[i+1][0],t));if(t>=k[k.length-1][0])v=k[k.length-1][1];return v};
let lit=.6;
function flames(x,y,z,r,h,k,t,sd,n=12,sm=1){if(k<=0)return;for(let i=0;i<n;i++){const a=hash(i,sd),b=hash(sd,i),q=(t*(1.0+a*.5)+a)%1;glow.add(x+(a-.5)*r*1.7+Math.sin(t*5+i)*r*.14,y+q*h,z+(b-.5)*r*1.7,r*(.62-.42*q),1.5,.42*(1-q*.6),.06,k*(1-q)*.85);if(i%2)glow.add(x+(b-.5)*r*1.3,y+q*h*.6,z+(a-.5)*r*1.3,r*(.36-.2*q),4,1.7,.35,k*(1-q)*.8)}
 if(sm)for(let i=0;i<9;i++){const a=hash(i,sd+20),q=(t*.30+a)%1;smoke.add(x-q*62+(a-.5)*r,y+h*.8+q*115,z+q*26*(a-.3),r*.8+30*q,.10+.16*(1-q),.085+.05*(1-q),.085,k*.44*(1-q)*Math.min(1,q*6))}
 for(let i=0;i<14;i++){const a=hash(i,sd+61),b=hash(i,sd+62),q=(t*(.28+.25*a)+b)%1;glow.add(x+(a-.5)*r*3-q*46+Math.sin(t*3+i)*5,y+q*(h*2.6),z+(b-.5)*r*3+Math.sin(t*2+i*2)*5,.7,6,2.1,.4,k*(1-q))}}
function splash(x,z,k,sd,big=1){if(k<=0||k>=1)return;const c=[.74*lit,.82*lit,.88*lit];for(let m=0;m<26;m++){const h=hash(sd,m),g=hash(m,sd),a=g*6.283,v=.35+.65*h,rd=(2+13*k)*v*big,H=(5+13*hash(m,sd+7))*4*k*(1-k)*(1.15-v*.6)*big;smoke.add(x+Math.cos(a)*rd,1.5+H,z+Math.sin(a)*rd,(1.4+2.6*h+3.4*k)*big,c[0],c[1],c[2],(1-k)*.20)}for(let m=0;m<9;m++){const a=m*.698+sd;smoke.add(x+Math.cos(a)*(3+13*k)*big,1,z+Math.sin(a)*(3+13*k)*big,(2+3*k)*big,c[0],c[1],c[2],(1-k)*.4)}}
function torch(x,y,z,t,i,e){const f=e*(.8+.2*Math.sin(t*19+i*5)*Math.sin(t*13+i*3));glow.add(x,y,z,1.7,7,3.1,.8,f);glow.add(x,y-1,z,12,.9,.34,.08,.28*f)}
const near=(t,i)=>shotAt(t)===i;
const ALT=[A[6]-.35,[812,30,128],[640,16,20],[796,25,116],[620,18,10],34,32,150,'low','low',2],AL2=[A[24]+2.05,[236,10,392],[40,46,60],[206,15,372],[30,44,60],38,36,330,'red','red',3];
function update(t){U.uTime.value=t;const si=shotAt(t),alt=si===9&&t>=ALT[0],al2=si===35&&t>=AL2[0],sh=alt?ALT:al2?AL2:SHOTS[si];ALT.end=SHOTS[9].end;AL2.end=SHOTS[35].end;const u=cl((t-sh[0])/(sh.end-sh[0])),e=CONT[si]||CONT[si-1]?ss(0,1,u):lp(u,ss(0,1,u),.45),V=(a,b)=>a.map((v,k)=>lp(v,b[k],e)),cp=V(sh[1],sh[3]),ctg=V(sh[2],sh[4]),fv=lp(sh[5],sh[6],e),sp=sh[7];
 let l=mixL(LOOK[sh[8]],LOOK[sh[9]],u);const days=sh[11]||0;if(days){const w=u*days*TAU+.67,q=Math.cos(w-.67-.0),f=(((w-.67)/TAU+.5)%1+1)%1,dk=.5+.5*q;l.az=50+120*(f-.5);l.el=6+24*Math.pow(.5+.5*q,1.3);l.si*=.02+.98*Math.pow(dk,.8);l.top=l.top.clone().multiplyScalar(.42+.58*dk);l.hor=l.hor.clone().multiplyScalar(.44+.56*dk);l.am*=.85+.15*dk;l.la=lp(1.3,.1,dk)}
 const cid=alt?99:al2?98:si,cut=cid!==curShot;curShot=cid;const fl=flash(t),shk=[[A[14]-.15,1.6,1.6],[A[22]+.85,1.9,1.4],[A[23]-.5,3,.35]].reduce((s,[a,d,g])=>s+(t>=a&&t<a+d?(1-(t-a)/d)**1.5*g:0),0);
 cam.position.set(cp[0]+Math.sin(t*.7)*sp*.004+shk*Math.sin(t*61),cp[1]+Math.sin(t*.9)*sp*.0025+shk*Math.cos(t*53),cp[2]);cam.fov=fv;cam.near=sh[10];cam.updateProjectionMatrix();cam.lookAt(ctg[0]+shk*.7*Math.sin(t*47),ctg[1],ctg[2]);cam.updateMatrixWorld();
 lit=.35+.13*l.si+fl;litW=lit*.9;nearD=95;
 // the state of the land and the city
 const past=ss(Be[0]+1.6,Be[0]+4.4,t),fut=ss(A[27]-.2,Be[27]-.3,t);
 const br=ss(A[22]+.8,A[22]+1.5,t);
 const p=t<A[7]?1-past:key(t,[A[8]+1.6,0],[Be[8]+.3,.20],[A[9]+3.1,.23],[Be[9],.25],[A[10]-.1,.27],[Be[10]+.1,.76],[A[14]+2.3,.76],[Be[14]+.2,.43],[A[18],.40],[A[21]-.5,.52],[A[21]+2.6,1]);
 const q=t<A[7]?1-past:key(t,[A[21]-.5,0],[A[21]+2.6,.10],[A[26]-.2,.10],[Be[26]+.2,.66],[A[27],.66],[Be[27]-.2,1]);
 const old=t<A[7]?ss(Be[0]+2.6,Be[0]+4.8,t):1-ss(A[27]+.6,A[27]+3.4,t),md=t<A[7]?1-ss(Be[0]+.5,Be[0]+2.4,t):ss(A[28]-1.7,A[28]+1.7,t),dem=t<A[8]-.45?0:cl((t-A[8]-.2)/3.6);
 setLand(p,q,0);const x0=X0(p),stormy=t>A[14]&&t<A[18];ancient.visible=old>.01;newer.visible=md>0;const lampF=l.la*.85;
 const ruin=ss(A[23],A[24],t);setCity(h=>old*(((h.x-B0[0])**2+(h.y-B0[1])**2<52*52)?1-.8*br:1)*(1-.35*ruin*(h.ph>.62?1:0)),lampF*(1-ruin*.7));setOld(h=>(1-ss(h.ph*.6,h.ph*.6+.35,dem))*old,lampF*(1-dem));setWall(br,old,lampF);ancient.temple.scale.y=Math.max(.001,old);ancient.temple.visible=old>.06;
 smoke.begin();glow.begin();const dust=(x,y,z,r,a,c)=>smoke.add(x,y,z,r,c[0],c[1],c[2],a),dc=[.62*lit,.52*lit,.40*lit];let fI=0,fP=[0,30,0];const tch=l.la>.4?l.la:0;
 // tents along the shore
 const tents=t>A[3]-.5&&t<A[24]&&!(t>A[17]-.45&&t<A[21]-.5);tentI.visible=tents;if(tents){TN.forEach((n,i)=>{const s=(t<A[9]-.3&&n[1]<-50)||(si===5&&n[1]>60)||alt||Math.abs(n[1]-30)<26&&n[0]<790?.001:n[2]*.95;put(tentI,i,n[0],gh(n[0],n[1])+.2,n[1],n[4],s,s,s)});tentI.instanceMatrix.needsUpdate=true;if(tch)for(let i=0;i<TN.length;i+=4)torch(TN[i][0]-13,gh(TN[i][0],0)+4,TN[i][1]+8,t,i,tch)}
 // --- 3: the army comes down to the shore
 if(si===5){const s_=t-sh[0],V_=10.4;for(let i=0;i<30;i++)for(let j=0;j<15;j++){if(j===7)continue;const Z=146+(j-7)*9.2+(hash(i,j)-.5)*1.4,X=772+i*11.5+(hash(j,i)-.5)*1.6-s_*V_;if(X<cam.position.x-14)continue;man('march',X,gh(X,Z)+3*cl((X-770)/200),Z,Math.PI+(hash(j,i)-.5)*.05,(s_*.86+hash(i,j)*.16+.5*(i%2)*0)%1,.96+hash(i,j+9)*.08)}
  const ax=806-s_*V_;man('alexw',ax,gh(ax,146)+3*cl((ax-770)/200),146,Math.PI,(s_*.95)%1,1.05);for(let i=0;i<46;i++){const h=hash(i,5),k=(t*.5+h)%1;dust(800+hash(i,2)*170,6+k*8,80+h*130,6+12*k,.05*(1-k)*Math.min(1,k*4),[.95*lit,.52*lit,.30*lit])}}
 // --- 4: the messengers
 if(si===6||si===7||si===4){for(const[uu,k,d]of[[43.05,'tyr2',-2.2],[43.3,'guardT',0],[43.95,'tyr0',-2],[42.75,'arch0',-2],[44.2,'tyr2',-2.2],[44.5,'tyr3',-2]]){if(k==='guardT')continue;const w=wp(uu,d);man(k,w[0],WT,w[1],k==='tyr0'?w[2]+1.5:w[2],0,1,0,Math.sin(t*2+uu*9)*.02)}
  if(si===6)for(const[uu,a]of[[43.42,.35],[43.68,-.3]]){const w=wp(uu,-.6);man('herald0',w[0],WT,w[1],w[2]+a+Math.PI*.12,0,1)}
  if(si===7)[[43.42,A[4]+2.85,0],[43.68,A[4]+3.3,1]].forEach(([uu,t0,i])=>{const w=wp(uu,3),s=t-t0;if(s<0){man('herald0',w[0]-3.6,WT,w[1],w[2],0,1);return}const X=w[0]+38*s,Y=WT+3+5*s-26*s*s;if(Y>-6)man('fall0',X,Y,w[1]+(i?4:-3)*s,w[2],0,1,s*1.2*(i?1:-1),-s*2.4);const ts=(5+Math.sqrt(25+4*26*41))/52;splash(w[0]+38*ts,w[1]+(i?4:-3)*ts,(s-ts)/.9,i+3,.42)})}
 // --- 5, 6, 7: Alexander on the shore
 if(alt)for(let i=0;i<13;i++)for(let j=0;j<22;j++){const X=738+i*10.5+(hash(i,j)-.5)*1.5,Z=-60+j*9.4+(hash(j,i)-.5)*1.5;man('guard0',X,gh(X,Z),Z,Math.PI+(hash(i,j+3)-.5)*.1,0,.96+.08*hash(i,j+5),0,Math.sin(t*1.2+i*3+j)*.008)}
 if(si>=8&&si<=11){const ax=si===10?739:712,g=gh(ax,29);man(si>=10?'alexp':'alex',ax,g,29,Math.PI,0,1.04,0,Math.sin(t*1.1)*.008);[[728,14],[731,46],[741,22],[738,58],[726,64],[742,-4],[752,38]].forEach(([x,z],i)=>alt||si===9||si===10&&(z>30||x===741||x===728)||man('guard0',x,gh(x,z),z,Math.PI+(hash(i,3)-.5)*.3,0,.98,0,Math.sin(t*1.3+i)*.008));}
 // --- 8: the old city comes down, the road begins
 if(dem>0&&dem<1)oldL.forEach((o,i)=>{const k=(dem-o.ph*.6)/.42;if(k>0&&k<1)for(let m=0;m<4;m++){const h=hash(i,m+9);dust(o.x+(h-.5)*26,5+k*(12+12*h),o.y+(hash(m,i)-.5)*26,8+14*k,(1-k)*.62*Math.min(1,k*5),dc)}});
 const building=(si>=12&&si<=15)||si===31;stI.visible=si===12||si===15||si===31;if(stI.visible){const T0=sh[0]-1,D_=sh.end-sh[0]+1;ST.forEach((s,i)=>{const a=(t-(T0+s[0]*D_))/1.05,o=s[1],tx=Math.max(x0-8,176);if(a>0&&a<1){const z=6.5+Math.sin(Math.PI*Math.min(1,a*1.25))*7-Math.max(0,a-.55)*20;put(stI,i,lp(tx+16,tx-7,a),z,lp(s[2]*.7,s[2],a),a*3+i,s[3]*.8,s[3]*.8,s[3]*.8,a*4,a*3)}else put(stI,i,0,-90,0,0,.01,.01,.01);if(a>=1&&a<1.7)splash(tx-7,s[2],(a-1)/.7,i,.5)});stI.instanceMatrix.needsUpdate=true}
 // carriers on the road, both directions
 if(building){const n=si===14?64:90,L=si===14?150:760-x0;for(let i=0;i<n;i++){const s=i%2?-1:1,v=si===15?60:s>0?8.4:10.2,X=si===14?540+(((i+hash(i,21)*2.6)/n*L*1.0+(s>0?-t*v:t*v))%L+L)%L:x0+12+(((i+hash(i,21)*1.6)/n*L*3+(s>0?-t*v:t*v))%L+L)%L,Z=s*(3.5+hash(i,22)*13);if(X<x0+8)continue;man(s>0?'carry':'march',X,gh_(X,Z,p,q),Z,(s>0?Math.PI:0)+(hash(i,23)-.5)*.34,(t*(s>0?1.0:.85)+hash(i,4))%1,.92+.11*hash(i,25))}}
 if(si===12)for(let i=0;i<70;i++){const h=hash(i,8),X=725+((i*9.7-t*8.5)%150+150)%150,Z=-60+Math.sin(i*2.1)*52;man('carry',X,gh(X,Z),Z,Math.PI-.35,(t+h)%1,.97)}
 // --- 9: laughing on the wall
 if(si===13){const P_=['tyr0','tyr3','tyr1','tyr2','tyr3','tyr0','arch0','tyr3','tyr1','tyr0'];for(let i=0;i<10;i++){const uu=43.0+i*.21,w=wp(uu,-1.9),k=P_[i];man(k,w[0],WT+(k==='tyr1'?Math.abs(Math.sin(t*6+i))*.9:Math.abs(Math.sin(t*9+i*1.7))*.22),w[1],w[2]+(hash(i,6)-.5)*.7,0,1,Math.sin(t*7+i)*.03,Math.sin(t*8+i*2)*.045)}}
 // --- 11: the arrows
 const vol=t>A[11]-.3&&t<A[12]+8.6;arI.visible=vol;if(si===16||si===17||si===19){for(let i=0;i<15;i++){const w=wp(42.6+i*.2,-1.7);man('arch0',w[0],WT,w[1],w[2]+(-w[1]*.004),0,1,0,Math.sin(t*2+i)*.012)}}
 if(vol){const t0=si>=18?A[12]+4.6:A[11]+1.15,ev=si>=18?3.4:2.3;AR.forEach((r,i)=>{const up=si>=18&&i%2,w=wp(42.6+(i%15)*.2,1.5),tx=si>=18?316+r[1]*40:300+r[1]*70,tz=(r[2]-.5)*44,s0=t0+(i%3)*.75+r[3]*.35,f=1.15+r[1]*.2,s=(t-s0)/f;if(s<0||t<sh[0]-.2&&0){put(arI,i,0,-90,0,0,.01,.01,.01);return}const k=Math.min(1,s),H=26+r[2]*10,y1=si>=18?30+r[3]*40:5.6,X=lp(w[0],tx,k),Y=lp(WT+7,y1,k)+4*H*k*(1-k),Z=lp(w[1],tz,k),vx=tx-w[0],vz=tz-w[1],vy=y1-WT-7+4*H*(1-2*k),hd=Math.atan2(-vz,vx),pt=Math.atan2(vy,Math.hypot(vx,vz));if(up){const k2=k,xs=306,ys=74+r[3]*5,zs=(i%4<2?17:-17)+(r[2]-.5)*12,tx2=w[0]-4,tz2=wp(41.6+r[0]*5,0)[1],y2=WT+3,dx=tx2-xs,dz=tz2-zs,dy=y2-ys+4*10*(1-2*k2);O.position.set(lp(xs,tx2,k2),lp(ys,y2,k2)+40*k2*(1-k2),lp(zs,tz2,k2));if(s>=1)O.position.y=-90;O.rotation.set(0,Math.atan2(-dz,dx),Math.atan2(dy,Math.hypot(dx,dz)),'YZX')}else{O.position.set(X,Y,Z);O.rotation.set(0,hd,pt,'YZX')};O.scale.setScalar(1.05);O.updateMatrix();arI.setMatrixAt(i,O.matrix);O.rotation.order='XYZ'});arI.instanceMatrix.needsUpdate=true}
 if(si===17){for(let i=0;i<34;i++){const X=296+(i%9)*8.4,Z=((i*5)%7-3)*6.4;man(i%3===0?'guard0':'carry',X,gh_(X,Z,p,q),Z,i%3===0?Math.PI:hash(i,2)*6,i%3?hash(i,1):0,.97,0,i%3===0?-.12:0)}}
 // --- 12: the towers
 const tw=si>=18&&si<=23||si>=31&&si<=36;siege.forEach((g,i)=>{const on=tw;g.visible=on;if(!on)return;const X=si<24?lp(388,X0(.76)+30,cl((t-A[12]+.6)/5.4)):si===31?Math.max(x0+34,lp(560,X0(1)+42,ss(sh[0],sh.end-.4,t)))+i*4:X0(1)+42+i*4,bn=si<24?ss(A[14]-.1,A[14]+2.2,t):0,dn=si===23?ss(A[14]+2.7+i*.5,A[14]+5.3+i*.4,t):0;g.position.set(X+i*3,4.6-dn*56,(i?17:-17)+dn*(i?10:-10));g.rotation.set(dn*(i?.55:-.5),0,dn*.2+(si===18?Math.sin(t*9)*.004:0));g.scale.setScalar(.86);const f=g.fl.geometry.attributes.position;for(let k=0;k<f.count;k++)f.setZ(k,Math.sin(f.getX(k)*.5-t*8+i)*f.getX(k)*.1);f.needsUpdate=true;g.fl.geometry.computeVertexNormals();
  if(bn>0){const wet=si===23?1-ss(A[14]+3.4,Be[14],t)*.75:1;g.updateMatrix();for(let j=0;j<6;j++)if(si===23){_v.set((hash(j,i)-.5)*14,9+j*15,(hash(i,j)-.5)*14+(i?0:12)).applyMatrix4(g.matrix);if(_v.y>3)flames(_v.x,_v.y,_v.z,8,20,bn*wet,t,j+i*9,14,j%2)}else flames(X+(hash(j,i)-.5)*16-(i?6:15),9+j*13*bn-dn*20,(i?31:-17)+(hash(i,j)-.5)*10,10,30,bn*wet*(j*.12<bn?1:0),t,j+i*9,18,j%2)}});
 if(si>=22&&si<=23){fI=ss(A[14]-.1,A[14]+.6,t)*(si===23?(1-ss(A[14]+3.4,Be[14],t)*.8)*.5:.42);fP=[270,56,70]}
 if(si===18){for(let i=0;i<54;i++){const s=i%2?-1:1,X=lp(402,331,cl((t-A[12]+.6)/5.4))+(i>>1)*8.2,Z=s*(9+(i%3)*0)-0;const XX=X+18;man('march',XX,gh_(XX,Z,p,q),s*33*.62+((i>>1)%2)*3*s,Math.PI,(t*1.08+hash(i,4)*.2)%1,.97)}for(let i=0;i<8;i++){const X=lp(406,335,cl((t-A[12]+.6)/5.4));man('run',X+4,gh_(X,0,p,q),(i-3.5)*9,Math.PI,(t*.98+i*.13)%1,.95)}}
 if(si===19||si===22)for(let i=0;i<40;i++){const X=lp(300,420,hash(i,1)),Z=(hash(i,2)-.5)*42;if(Math.abs(X-322)<16&&Math.abs(Math.abs(Z)-17)<13)continue;if(si===22){const a=(t-A[14])*16;man('run',X+Math.max(0,a)*1.4,gh_(X,Z,p,q),Z,0,(t*1.3+hash(i,4))%1,.97)}else man('guard0',X,gh_(X,Z,p,q),Z,Math.PI,0,.97)}
 // --- 13: the fire ship
 const fsOn=si>=20&&si<=22;barI.visible=fsOn;logI.visible=fsOn||si===24||si===25||si===26;if(logI.visible&&!fsOn){for(let i=0;i<40;i++){const X=300+hash(i,41)*175,Z=(hash(i,42)-.5)*150;put(logI,i,X+Math.sin(t*.5+i)*2,.4+Math.sin(t*1.3+i*2)*.5,Z,hash(i,43)*6,1.1+hash(i,44),1.1,1+hash(i,45)*.6,Math.sin(t+i)*.08,Math.sin(t*1.2+i)*.1)}logI.instanceMatrix.needsUpdate=true}if(fsOn){const go=ss(A[13]+3.6,A[14]-.1,t),k=go*go*.35+go*.65,X=lp(226,x0-16,k),Z=lp(112,5,k),hd=lp(-.25,.95,ss(.0,.45,go))-ss(.45,1,go)*.35,sc=1.25;ship(X,Z,hd,t,{s:sc,sail:'tyr',ch:.4,sails:si===20?.12:si===22?1-ss(A[14]-.2,A[14]+1.5,t):1,oars:0,seed:1});const c=Math.cos(hd),s_=Math.sin(hd),at=(a,b)=>[X+a*c*sc+b*s_*sc,Z-a*s_*sc+b*c*sc];
  for(let i=0;i<16;i++){const[x,z]=at(-13+(i%8)*4.1+(i%8>3?2:0),i<8?2.4:-2.4);put(barI,i,x,8.6+Math.sin(t*1.5+2)*.9,z,i,1.05,1.05,1.05)}for(let i=0;i<40;i++){const[x,z]=at(6+(i%10)*1.2,0);put(logI,i,x,9+Math.floor(i/10)*1.1,z,hd+(hash(i,3)-.5)*.25,1,1,1)}barI.instanceMatrix.needsUpdate=logI.instanceMatrix.needsUpdate=true;
  if(si===20)[[-19,1.5,'tyr0',2.4],[-5,3.4,'tyr3',.9],[1,-3.4,'tyr1',.2],[19,-1.6,'tyr0',2.9],[15,3.2,'arch0',-.6]].forEach(([a,b,k,r],i)=>{const[x,z]=at(a,b);man(k==='arch0'?'tyr3':k,x,8.2+Math.sin(t*1.5+2)*.9+Math.abs(Math.sin(t*3+i))*.2,z,hd+r,0,.8)});
  const f=ss(A[13]+4.4,A[13]+5.9,t);for(let j=0;j<5;j++){const[x,z]=at(-20+j*9,0);flames(x,11,z,8.5,34,f*(si===22?1-ss(A[14]+1,A[14]+2.4,t)*.4:1),t,j+40,17,j%2)}if(si===20){const[x,z]=at(-19,4);torch(x+2,19,z,t,1,1.2);}if(si===21){fI=f*.09;fP=[X-14,48,Z+34]}if(si===20){const[a,b]=at(-4,16);fI=.10+.012*Math.sin(t*17);fP=[a,30,b]}
  const im=(t-A[14]+.12)/1.5;if(im>0&&im<1)for(let i=0;i<46;i++){const h=hash(i,31),g=hash(i,77),r=Math.sqrt(im);glow.add(x0+(h-.3)*70*r,14+g*70*r,(g-.5)*90*r+5,9*(1-im)+2,2.6,.9*(1-im),.14,(1-im)*.55);glow.add(x0+(g-.3)*95*r,12+h*110*im*(1.5-im),(hash(i,5)-.5)*120*r,.9,7,2.6,.5,1-im)}}
 // --- 14: the storm breaks the road
 if(si===23){for(let i=0;i<9;i++){const h=hash(i,17),k=(t*.8+h)%1,X=lp(x0-10,x0+170,hash(i,3));splash(X,(i%2?1:-1)*(27+hash(i,9)*4),k,i+60,si===23?1.15:.6)}}
 // --- 16: alone in the rain
 if(si===25||si===26){man('alex',500,gh_(500,1,p,q),1,Math.PI,0,1.04,0,Math.sin(t*1.1)*.008);[[528,-13],[532,14],[541,2]].forEach(([x,z],i)=>man('guard0',x,gh_(x,z,p,q),z,Math.PI+.2*(i-1),0,.98))}
 // --- 17: Tyre celebrates
 if(si===27){for(let i=0;i<13;i++){const w=wp(42.2+i*.24,-1.8),k=['tyr1','tyr1','tyr3','tyr1','tyr0'][i%5];man(k,w[0],WT+Math.abs(Math.sin(t*5.2+i*1.3))*(k==='tyr1'?1.5:.2),w[1],w[2]+(hash(i,6)-.5)*.9,0,1,0,Math.sin(t*5+i)*.05)}}
 // --- ships
 if(si===3||si===4||si===2||(si===1&&past>.55))[[330,-190],[395,150],[60,370],[-280,40],[420,-240]].forEach(([x,y],i)=>ship(x+Math.sin(t*.25+i)*14,y+t*2,i*1.3+.4,t,{s:si===1?Math.max(.01,ss(.55,1,past)):1,sail:'tyr',seed:i,ch:l.ch}));
 if([8,9,11,15].includes(si))(si===9?[[330,-150],[60,-420],[120,360]]:[[300,-120],[420,150],[330,190],[250,-230]]).forEach(([x,y],i)=>ship(x+Math.sin(t*.25+i)*14,y,i*1.7+.4,t,{sail:'tyr',seed:i,ch:l.ch}));
 if(si===28||si===29){for(let i=0;i<118;i++){const r=Math.floor(i/13),c=i%13-6,h=hash(i,71),X=50+c*62+(h-.5)*30+(r%2)*30,Z=(si===28?690:560)+r*74+hash(i,72)*30-(t-A[18])*15;if(si===29){let bad=false;for(let m=0;m<=12&&!bad;m++){const uu=m/12,tt=lp(sh[0],sh.end,uu),zz=Z+(t-tt)*15,ee=lp(uu,ss(0,1,uu),.45);if(Math.abs(X-lp(96,70,ee))<30&&Math.abs(zz-lp(700,590,ee))<46)bad=true}if(bad)continue}ship(X,Z,Math.PI/2+(hash(i,77)-.5)*.55,t+h*3,{sail:['lin','red','och','lin'][i%4],seed:i*.7,ch:.15,crew:si===29?4:0})}}
 if(si===30||si===31||si===36&&0){for(let i=0;i<84;i++){const a=i/84*TAU+t*.012,k=1.62+.30*(i%2)+.05*hash(i,5),X=185*k*Math.cos(a),Z=270*k*Math.sin(a);const a0=i/84*TAU+A[20]*.012,X0_=185*k*Math.cos(a0),Z0_=270*k*Math.sin(a0);if(Math.abs(Z0_)<62&&X0_>0)continue;if(si===31&&X0_>120&&Math.abs(Z0_)<160)continue;ship(X,Z,-a-Math.PI/2,t+hash(i,4)*3,{sail:['lin','red','och','lin'][i%4],seed:i*.7,ch:.1,sails:si===30?1:.12})}if(si===30)for(let i=0;i<46;i++){const X=520+(i%8)*50+hash(i,6)*20,Z=(i%2?1:-1)*(130+Math.floor(i/8)*62);if(X>650)continue;ship(X,Z,Math.PI,t+i,{sail:['lin','red','och'][i%3],seed:i,ch:.1})}}
 // --- 21, 22: rams along the wall
 rigI.visible=beamI.visible=rhI.visible=si===32||si===33;if(si>=32&&si<=36){for(let i=0;i<7;i++){if(si===33&&i===4){for(const k of[rigI,beamI,rhI])put(k,i,0,-90,0,0,.01,.01,.01);continue}if(si===32&&i<2){for(const k of[rigI,beamI,rhI])put(k,i,0,-90,0,0,.01,.01,.01);continue}const off=(i-3)*66,sl_=si===32?(t-sh[0])*5-10:6,[X,Z]=bp(si>=34?64+Math.abs(i-3)*8:52+Math.abs(off)*Math.abs(off)*.0016,off+sl_+(si>=33&&i===3?0:0)),hd=Math.atan2(BN[1],-BN[0]);ship(X,Z,hd,t+i,{sail:'lin',seed:i,ch:.12,sails:.12,oars:1,crew:i===3||i===4?5:3,s:1.05});if(si<34){const m=((t*.42+i*.37)%1),out=m<.62?-7*ss(0,.62,m):lp(-7,8,ss(.62,.74,m)),c=Math.cos(hd),s_=Math.sin(hd);put(rigI,i,X+8*c,4+Math.sin(t+i)*.4,Z-8*s_,hd,1,1,1);put(beamI,i,X+(24+out)*c,16,Z-(24+out)*s_,hd,1,1,1);put(rhI,i,X+(42+out)*c,16,Z-(42+out)*s_,hd,1,1,1);const h=(m-.72)/.24;if(h>0&&h<1){const[wx_,wz_]=[X+(45)*c,Z-45*s_];for(let j=0;j<8;j++)dust(wx_+(hash(j,i)-.5)*9,16+(hash(i,j)-.4)*16*h-h*5,wz_+(hash(j,i+3)-.5)*9,3+8*h,(1-h)*.6,dc)}}else put(rigI,i,0,-90,0,0,.01,.01,.01)}if(si<34){rigI.count=beamI.count=rhI.count=7;for(const k of[rigI,beamI,rhI])k.instanceMatrix.needsUpdate=true}
  for(let i=0;i<26;i++){const uu=2.4+i*.5;if(br>.02&&uu>6.6&&uu<10.4)continue;const w=wp(uu,-1.8);if(si<35)man(i%3?'arch0':'tyr2',w[0],WT,w[1],w[2],0,1)}}
 // the wall falls
 const bt=t-A[22]-.8;dbI.visible=bt>0&&t<A[26]-.4;if(bt>0&&dbI.visible){const DS=si===34?.72:.85;DB.forEach((d,i)=>{const s=Math.min(bt,2.2);let z=d[1]+d[3]*s-38*s*s,n=d[2]*s*1.1-2,y=d[0]*1.25+d[4]*s;if(z<6)z=5.5+Math.max(0,3-Math.abs(n)*.2)-(si===34?2.6:0);const[X,Z]=bp(n,y);put(dbI,i,X,z,Z,d[6]*6+(z>9?s*5:0),d[5]*DS,d[5]*DS,d[5]*DS,z>9?s*6:d[6],0)});dbI.instanceMatrix.needsUpdate=true;for(let i=0;i<90;i++){const h=hash(i,31),g=hash(i,77),k=(bt-h*.35)/(1.2+g*1.2);if(k>0&&k<1){const r=Math.sqrt(k),[X,Z]=bp((h-.4)*80*r,(g-.5)*(70+70*r));dust(X,10+g*30+r*34*h,Z,10+28*r,(1-k)*.55,[dc[0]*1.25,dc[1]*1.1,dc[2]])}}}
 // --- 23: the charge
 if(si===34){const hd=Math.atan2(BN[1],-BN[0]);const s_=t-sh[0],V_=9.2,hy=(n,X,Z)=>Math.max(1.3,gh(X,Z)+.2+2.2*Math.exp(-(n*n)/110));for(let i=0;i<50;i++){const row=Math.floor(i/6),lat=((i%6)-2.5)*7+(hash(i,3)-.5)*2-3,n=27+row*13+(hash(i,4)-.5)*4-s_*V_;if(row===0&&Math.abs(lat)<8)continue;const[X,Z]=bp(n,lat);man('run',X,hy(n,X,Z),Z,hd+(hash(i,8)-.5)*.1,(s_*.74+hash(i,9))%1,.98)}const n=20-s_*V_,[X,Z]=bp(n,1);man('alexr',X,hy(n,X,Z),Z,hd,(s_*.74)%1,1.05);
  for(let i=0;i<20;i++){const h=hash(i,12),k=(t*.35+h)%1,[a,b]=bp((h-.5)*50,(hash(i,13)-.5)*70);dust(a,7+k*22,b,8+16*k,.09*(1-k)*Math.min(1,k*5),dc)}[[4,-38],[-6,40]].forEach(([n_,y],j)=>{const[a,b]=bp(n_,y);flames(a,9,b,7,26,.9,t,70+j,11,1)});fI=.045;const g=bp(10,-40);fP=[g[0],24,g[1]]}
 // --- 24: evening
 if(si===35){const F=[[60,150],[96,90],[20,190],[-40,120],[110,-40],[-90,40],[40,-120],[70,60]];F.forEach((f,j)=>flames(f[0],16,f[1],11,34,.95,t,80+j,11,1));fI=.42;fP=[50,52,110];for(let i=0;i<22;i++){const w=wp(i*2+.4,-1.8);if(i*2>6&&i*2<10)continue;man('guard0',w[0],WT,w[1],w[2],0,1)}for(let i=0;i<34;i++){const a=i/34*TAU,X=185*1.55*Math.cos(a),Z=270*1.5*Math.sin(a);if(X>150&&Math.abs(Z)<60)continue;ship(X,Z,-a-1.2,t+i,{sail:'lin',seed:i,ch:.05,sails:.12,oars:0})}}
 if(old>.3&&tch&&si<35)for(let i=0;i<44;i+=2){const w=WP[i];if(br>.1&&i>=6&&i<=10)continue;torch(w[0]*1.035,29,w[1]*1.03,t,i,tch*.8*old)}
 if(si===36){const F=[[60,150],[-40,120],[70,60]];F.forEach((f,j)=>{for(let i=0;i<10;i++){const a=hash(i,j+20),k=(t*.10+a)%1;dust(f[0]-k*90,30+k*150,f[1]+k*20,12+40*k,.22*(1-k)*Math.min(1,k*5),[.20,.17,.17])}})}
 RB.forEach((r,i)=>{const on=r[0]>x0+2&&q<.75?1:0,k=on*(1-q*1.2)*ss(x0-1,x0+5,r[0])*((si===14||si===15||si===17||si===18||si===31||si===25)&&Math.abs(r[1])<21?.001:1);put(rbI,i,r[0],Math.abs(r[1])>22?1.6-q*3:4.6-q*3,r[1]*half(r[0],q>.3?0:q)/25,r[3],Math.max(.001,k*r[2]),Math.max(.001,k*r[2]),Math.max(.001,k*r[2]))});rbI.instanceMatrix.needsUpdate=true;rbI.visible=p>0&&q<.75;
 // --- today
 if(md>0){moI.forEach(k=>{k.L.forEach((m,i)=>put(k,i,m[0],gh(m[0],m[1])-1.4,m[1],m[3]>.5?Math.PI/2:0,1,Math.max(.001,ss(m[3]*.6,m[3]*.6+.35,md)),1));k.instanceMatrix.needsUpdate=true});TR.forEach((m,i)=>{const s=m[2]*Math.max(.001,ss(m[3]*.6,m[3]*.6+.35,md));put(trI,i,m[0],gh(m[0],m[1])-1,m[1],m[3]*6,s,s,s)});trI.instanceMatrix.needsUpdate=true;const rp=road.geometry.attributes.position;for(let i=0;i<rp.count;i++){const x=rp.getX(i);rp.setY(i,height(x,0,p,q,n2(x,0))+.9)}rp.needsUpdate=true;road.geometry.computeVertexNormals();for(let i=0;i<60;i++){const x=-90+i*17,s=i%2?1:-1,y=height(x,0,p,q,.5)+.5;put(lpI,i,x,y,s*8.5,s>0?Math.PI:0,1,md,1);put(lbI,i,x,y+9*md,s*6,0);lbI.setColorAt(i,_c.setRGB(6*l.la,3.6*l.la,1.5*l.la))}lpI.instanceMatrix.needsUpdate=lbI.instanceMatrix.needsUpdate=lbI.instanceColor.needsUpdate=true;
  const cv_=ss(.6,.95,md);for(let i=0;i<64;i++){const s=i%2?1:-1,sp_=17+hash(i,2)*5,X=((i*15.5+s*t*sp_)%990+990)%990-90,Y=height(X,0,p,q,n2(X,0))+1.1;put(carI,i,X,Y,s*3.4,s>0?0:Math.PI,cv_*.92,cv_*.92,cv_*.92);if(cv_>.9&&l.la>.6){const f=l.la*.55;for(const z of[-1.4,1.4]){glow.add(X+s*4.6,Y+1.7,s*3.4+z,.9,6,5,3.4,f);glow.add(X-s*4.5,Y+1.9,s*3.4+z,.7,6,.5,.2,f)}glow.add(X+s*9,Y+.6,s*3.4,6,.8,.66,.42,f*.35)}}carI.instanceMatrix.needsUpdate=true}
 U.uLamp.value=l.la*md;U.uWet.value=Math.max(l.ra,si===24?.8:0,si===23?.8:0);
 // the road he saw in his mind
 dsI.visible=si===11;if(dsI.visible){const du=cl((t-sh[0]-.1)/1.6);for(let i=0;i<26;i++){const k=cl(du*27-i),X=688-i*19.5;put(dsI,i,X,2.6,0,0,Math.max(.001,k),1,Math.max(.001,k*1.6));const g=k*(1+.5*Math.sin(t*5-i*.5));dsI.setColorAt(i,_c.setRGB(4.2*g,2.9*g,1.4*g))}dsI.instanceMatrix.needsUpdate=dsI.instanceColor.needsUpdate=true}road.visible=lpI.visible=lbI.visible=carI.visible=md>.12;
 for(const k in CR)CR[k].forEach(c=>c.end());shipsEnd();smoke.end();glow.end();
 bolts.forEach((m,i)=>{const d=t-FLT[i];m.visible=d>=0&&d<.3});boltM.color.setRGB(40*fl,48*fl,72*fl);
 // light
 fire.intensity=fI*15000*(.85+.15*Math.sin(t*23)*Math.sin(t*17));fire.position.set(...fP);
 const az=l.az*Math.PI/180,el=l.el*Math.PI/180;SKU.sd.value.set(Math.cos(az)*Math.cos(el),Math.sin(el),Math.sin(az)*Math.cos(el));SKU.sc.value.copy(l.sc).multiplyScalar(l.si/4);SKU.top.value.copy(l.top);SKU.hor.value.copy(l.hor);SKU.cl.value=l.cl;SKU.t.value=t+(days?u*days*8:0);SKU.fl.value=fl;
 sun.color.copy(l.sc);sun.intensity=l.si;sun.target.position.set(...ctg);sun.position.copy(sun.target.position).addScaledVector(SKU.sd.value,1500);const s=sun.shadow.camera;s.left=s.bottom=-sp;s.right=s.top=sp;s.near=200;s.far=3200;s.updateProjectionMatrix();sun.shadow.normalBias=sp<100?.12:sp<200?.4:1.2;sun.shadow.bias=sp<100?-.0003:-.0008;sun.target.updateMatrixWorld();
 hemi.color.copy(l.top).lerp(l.hor,.45);hemi.groundColor.copy(l.hor).multiplyScalar(.45);hemi.intensity=l.am*.75;bolt.intensity=fl*4.5;scene.environmentIntensity=l.am*.85;
 WU.t.value=t;WU.rain.value=l.ra;WU.chop.value=l.ch;WU.amb.value=(.12+.5*l.am*(l.hor.r+l.hor.g+l.hor.b)/3+.07*l.si);const dy=t<A[2]?1-past:ss(A[26],Be[27],t);WU.deep.value.copy(C('#0a3d52')).lerp(C('#0e6a92'),dy);WU.shal.value.copy(C('#2f8f8a')).lerp(C('#4fd0c4'),dy);
 rain.visible=l.ra>.01;RU.t.value=t;RU.a.value=l.ra;RU.cp.value.copy(cam.position).addScaledVector(cam.getWorldDirection(new THREE.Vector3()),190);
 FU.fc.value.copy(l.fc);FU.dn.value=l.dn;FU.hz.value=l.hz;FU.fh.value=l.fh;FU.cv.value=l.cv;FU.t.value=t;FU.fp.value.copy(fire.position);FU.fi.value=si===34?.02:si===20?.05:fI*.55;
 GU.ex.value=l.ex*(1+fl*.25)*(1-ss(DUR-.9,DUR-.05,t));GU.sh.value.setRGB(l.sh.x,l.sh.y,l.sh.z);GU.hi.value.setRGB(l.hi.x,l.hi.y,l.hi.z);GU.sa.value=l.sa;GU.co.value=l.co;GU.t.value=t%1;return cut||days>0}
const gh_=(x,z,p,q)=>x>coast(z)-6?gh(x,z)+.2:4.6+.0*z+(q>0?-.3*q:0);

function reflect(){vcam.copy(cam);const d=cam.getWorldDirection(new THREE.Vector3()),p=cam.position;vcam.position.set(p.x,-p.y,p.z);vcam.up.set(0,-1,0);vcam.lookAt(p.x+d.x*100,-(p.y+d.y*100),p.z+d.z*100);vcam.updateMatrixWorld();vcam.projectionMatrix.copy(cam.projectionMatrix);
 texM.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(vcam.projectionMatrix).multiply(vcam.matrixWorldInverse);
 water.visible=false;const rv=rain.visible;rain.visible=false;R.clippingPlanes=[new THREE.Plane(new THREE.Vector3(0,1,0),-.3)];R.setRenderTarget(refl);R.render(scene,vcam);R.clippingPlanes=[];water.visible=true;rain.visible=rv}
let fc=0,lastS=-1;window.draw=t=>{const nw=update(t);if(fc++%8==0||nw){const o=env;env=pm_.fromScene(es,0,1,9000,{size:64});scene.environment=env.texture;o&&o.dispose()}
 lastS=curShot;R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;reflect();R.setRenderTarget(rt);R.render(scene,cam);
 FU.sm.value=sun.shadow.map.texture;FU.sM.value.copy(sun.shadow.matrix);FU.cp.value.copy(cam.position);FU.iv.value.copy(cam.matrixWorld).multiply(cam.projectionMatrixInverse);
 pass(fogM,frt);const b=(s,d,x,y)=>{blM.uniforms.a.value=s.texture;blM.uniforms.d.value.set(x/s.width,y/s.height);pass(blM,d)};b(frt,frt2,1,0);b(frt2,frt,0,1);pass(mxM,hdr);pass(brM,BL[0][1]);b(BL[0][1],BL[0][0],1,0);b(BL[0][0],BL[0][1],0,1);b(BL[0][1],BL[0][0],0,.01);for(let i=1;i<6;i++){b(BL[i-1][0],BL[i][1],1,0);b(BL[i][1],BL[i][0],0,1)}
 pass(grM,null)};
window.shot=(t,q=.96)=>{draw(t);return R.domElement.toDataURL('image/jpeg',q)};window.READY=1;
