import{THREE,W,H,cl,lp,ss,hash,tx,bin,N3,ribbon,glows}from'./lib.js';
export const ER=6371,PJ=await(await fetch('tex/patches.json')).json(),HJ=await(await fetch('tex/hero.json')).json(),EX=HJ.ex,h0=HJ.h0;
const D2=Math.PI/180,X0=2636.3828125,Y0=1640.1953125,N0=4096;export const LON0=X0/N0*360-180,LAT0=Math.atan(Math.sinh(Math.PI*(1-2*Y0/N0)))/D2;
const sf=Math.sin(LAT0*D2),cf=Math.cos(LAT0*D2);
// east, up, south around the mountain, in km. hm = metres above the sea
export function geo(lon,lat,hm=h0,o=new THREE.Vector3()){const a=(lon-LON0)*D2,f=lat*D2,r=ER+(hm-h0)*EX/1000,cx=Math.cos(f)*Math.cos(a),e=Math.cos(f)*Math.sin(a),s=Math.sin(f);return o.set(r*e,r*(cf*cx+sf*s)-ER,-r*(cf*s-sf*cx))}
export const upAt=p=>new THREE.Vector3(p.x,p.y+ER,p.z).normalize();
export const G=new THREE.Scene();
export const U={sun:{value:new THREE.Vector3(...HJ.sun)},night:{value:1},hz:{value:new THREE.Vector4(.05,.08,.14,1)},hzk:{value:0},iran:{value:null},ik:{value:0},rect:{value:[]},FP:{value:Array.from({length:8},()=>new THREE.Vector4(0,0,0,1))},FC:{value:Array.from({length:8},()=>new THREE.Vector3())},FR:{value:new Float32Array(8)},lit:{value:1},cn:{value:new THREE.Vector4(0,0,1,1e9)},t:{value:0},n3:{value:N3},mk:{value:1}};
const load=async n=>({...PJ[n],day:await tx(`tex/${n}_day.jpg`),nl:await tx(`tex/${n}_nl.png`),hh:await bin(`tex/${n}_h.bin`)});
const P={};for(const n of'RTISN')P[n]=await load(n);U.iran.value=await tx('tex/iran.png');
const VS=`varying vec3 wp;varying vec2 mc,uv_;varying vec3 un;attribute vec2 m;void main(){uv_=uv;mc=m;wp=position;un=normalize(position+vec3(0.,${ER}.,0.));gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const FH=`precision highp float;precision highp sampler3D;varying vec3 wp;varying vec2 mc,uv_;varying vec3 un;uniform vec3 sun;uniform float night,ik,lit,t,hzk,mk;uniform vec4 hz,cn;uniform sampler2D iran;uniform vec4 FP[8];uniform vec3 FC[8];uniform float FR[8];uniform sampler3D n3;
vec3 shade(vec3 day,vec3 n,float li,float sh,float ao){
 float nl=max(0.,dot(n,sun)),up=dot(n,un)*.5+.5;vec3 D=pow(day,vec3(2.1));float lu=dot(D,vec3(.3,.59,.11));
 vec3 dayc=D*(vec3(3.5,2.05,1.10)*nl*sh+mix(vec3(.10,.12,.17),vec3(.24,.33,.52),up)*ao);
 vec3 nd=mix(vec3(lu),D,.45)*(vec3(.50,.68,1.0)*nl*sh*.62+vec3(.045,.07,.13)*ao)*mk;
 vec3 c=mix(dayc,nd,night);
 float I=texture2D(iran,(mc-vec2(73.,45.))/vec2(17.,13.)).r;bool in_=mc.x>73.&&mc.x<90.&&mc.y>45.&&mc.y<58.;if(!in_)I=0.;
 c*=mix(1.,mix(.34,1.18,I),ik);c+=vec3(.10,.028,.012)*I*ik*(.25+lu*2.2)*(.5+.9*nl)*night;
 float q=li*li;c+=(vec3(1.5,.72,.25)*q*.55+vec3(1.3,.95,.55)*q*q*.62)*night*night*lit*mix(1.,mix(.55,1.,I),ik);
 for(int i=0;i<8;i++){if(FC[i].r<=.002)continue;vec3 d=FP[i].xyz-wp;float l=length(d)/FP[i].w;c+=D*FC[i]*(.25+.75*max(0.,dot(n,normalize(d+un*FP[i].w*.35))))/pow(1.+l*l,2.);float rg=exp(-pow((l-FR[i])/(.10+.10*FR[i]),2.))*step(.01,FR[i]);c+=(D+.02)*FC[i]*rg*.55/(.4+FR[i]);}
 return c;}
vec3 haze(vec3 c){float L=length(wp-cameraPosition),alt=max(.02,length(cameraPosition+vec3(0.,${ER}.,0.))-${ER}.);float dens=(1.-exp(-L/(60.+alt*1.1)))*hzk;vec3 V=normalize(wp-cameraPosition);float s=pow(max(0.,dot(V,sun)),6.);return mix(c,hz.rgb*(1.+s*hz.w),dens);}
void cut(){if(dot(wp.xz,cn.xy)>cn.w&&cn.z>.5&&length(wp.xz)<60.)discard;}`;
const pos=['R','T','I','S','N'],rc=n=>{const p=P[n],k=128/2**p.z;return new THREE.Vector4(p.b[0]*k,p.b[2]*k,p.b[1]*k,p.b[3]*k)};
const holes={R:['T','I','S'],T:[],I:['N'],S:[],N:[]};
for(const n of pos){const p=P[n],gw=p.gw,gh=p.gh,V=new Float32Array(gw*gh*3),M=new Float32Array(gw*gh*2),UV=new Float32Array(gw*gh*2),q=new THREE.Vector3(),N=2**p.z;
 for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){const k=j*gw+i,u=(i/(gw-1)*(p.w-1)+.5)/p.w,v=(j/(gh-1)*(p.h-1)+.5)/p.h,x=lp(p.b[0],p.b[1],u),y=lp(p.b[2],p.b[3],v),lon=x/N*360-180,lat=Math.atan(Math.sinh(Math.PI*(1-2*y/N)))/D2;geo(lon,lat,p.hh[k],q);V.set([q.x,q.y,q.z],k*3);M.set([x*128/N,y*128/N],k*2);UV.set([u,v],k*2)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(V,3));g.setAttribute('m',new THREE.BufferAttribute(M,2));g.setAttribute('uv',new THREE.BufferAttribute(UV,2));const I=new Uint32Array((gw-1)*(gh-1)*6);let c=0;for(let j=0;j<gh-1;j++)for(let i=0;i<gw-1;i++){const a=j*gw+i;I.set([a,a+gw,a+1,a+1,a+gw,a+gw+1],c);c+=6}g.setIndex(new THREE.BufferAttribute(I,1));
 const hs=holes[n].map(rc),m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:{...U,day:{value:p.day},nl:{value:p.nl},ho:{value:hs.length?hs:[new THREE.Vector4()]}},vertexShader:VS,fragmentShader:FH+`uniform sampler2D day,nl;uniform vec4 ho[${Math.max(1,hs.length)}];
 void main(){cut();${hs.length?`for(int i=0;i<${hs.length};i++){vec4 h=ho[i];vec2 e=(h.zw-h.xy)*.004;if(mc.x>h.x+e.x&&mc.x<h.z-e.x&&mc.y>h.y+e.y&&mc.y<h.w-e.y)discard;}`:''}${n==='N'?`if(max(abs(wp.x),abs(wp.z))<${(HJ.half-.02).toFixed(3)}&&wp.y>-20.)discard;`:''}
 vec4 q=texture2D(nl,uv_);vec2 a=q.rg*2.-1.;vec3 E=normalize(cross(vec3(0.,0.,-1.),un)),No=cross(un,E);vec3 N_=normalize(E*a.x+No*a.y+un*sqrt(max(.02,1.-dot(a,a))));
 vec3 d=texture2D(day,uv_).rgb;${n==='N'?`{float L=length(wp-cameraPosition),f=1.-smoothstep(14.,60.,L);if(f>0.){vec3 s=wp*vec3(1.,1.4,1.);float n1=texture(n3,s*.31).r,n2=texture(n3,s*1.07).r,sl=smoothstep(.10,.5,length(a));vec3 g=vec3(texture(n3,s*.31+vec3(.012,0.,0.)).r-n1,0.,texture(n3,s*.31+vec3(0.,0.,.012)).r-n1)*3.4+vec3(texture(n3,s*1.07+vec3(.012,0.,0.)).r-n2,0.,texture(n3,s*1.07+vec3(0.,0.,.012)).r-n2)*2.2;N_=normalize(N_-g*f*sl);d=mix(d,vec3(.40,.325,.265),sl*.6)*(1.-sl*.22+f*sl*((n1-.5)*.5+(n2-.5)*.4));}}`:''}${n==='R'?'d*=mix(1.,.55,smoothstep(.02,.14,d.b-d.r));':''}
 gl_FragColor=vec4(haze(shade(d,N_,q.b,1.,1.)),1.);}`}));m.frustumCulled=false;G.add(m)}
// the mountain
{const n=HJ.n,hh=P.H=await bin('tex/P_h.bin'),V=new Float32Array(n*n*3),UV=new Float32Array(n*n*2),M=new Float32Array(n*n*2);for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*n+i,x=(i/(n-1)*2-1)*HJ.half,z=(j/(n-1)*2-1)*HJ.half;V.set([x,(hh[k]-h0)*EX/1000-(x*x+z*z)/2/ER,z],k*3);UV.set([i/(n-1),j/(n-1)],k*2);M.set([(X0+x*1000/31.80057/256)/32,(Y0+z*1000/31.80057/256)/32],k*2)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(V,3));g.setAttribute('uv',new THREE.BufferAttribute(UV,2));g.setAttribute('m',new THREE.BufferAttribute(M,2));const I=new Uint32Array((n-1)*(n-1)*6);let c=0;for(let j=0;j<n-1;j++)for(let i=0;i<n-1;i++){const a=j*n+i;I.set([a,a+n,a+1,a+1,a+n,a+n+1],c);c+=6}g.setIndex(new THREE.BufferAttribute(I,1));
 const m=new THREE.Mesh(g,new THREE.ShaderMaterial({side:2,uniforms:{...U,day:{value:await tx('tex/P_day.jpg')},ns:{value:await tx('tex/P_ns.png')},ao:{value:await tx('tex/P_ao.jpg')},nl:{value:P.N.nl}},vertexShader:VS,fragmentShader:FH+`uniform sampler2D day,ns,ao,nl;
 void main(){cut();vec4 q=texture2D(ns,uv_);vec2 a=q.rg*2.-1.;float L=length(wp-cameraPosition);vec3 N_=normalize(vec3(a.x,sqrt(max(.02,1.-dot(a,a))),-a.y));
 vec3 s=wp*vec3(1.,1.6,1.);float n1=texture(n3,s*.9).r,n2=texture(n3,s*3.1).r,n4=texture(n3,s*9.7).r,f=1.-smoothstep(1.2,5.,L);vec3 g=vec3(texture(n3,s*3.1+vec3(.004,0.,0.)).r-n2,0.,texture(n3,s*3.1+vec3(0.,0.,.004)).r-n2)*2.2+vec3(texture(n3,s*9.7+vec3(.01,0.,0.)).r-n4,0.,texture(n3,s*9.7+vec3(0.,0.,.01)).r-n4)*1.3;N_=normalize(N_-g*f);
 vec3 d=texture2D(day,uv_).rgb*(1.+f*((n2-.5)*.34+(n4-.5)*.34));
 float li=texture2D(nl,(mc*32.-vec2(2629.,1633.))/15.).b;
 gl_FragColor=vec4(haze(shade(d,N_,li,q.b,texture2D(ao,uv_).r*1.15)),1.);}`}));m.frustumCulled=false;G.add(m)}
export const hAt=(x,z)=>{const n=HJ.n,u=cl((x/HJ.half*.5+.5)*(n-1),0,n-1.001),v=cl((z/HJ.half*.5+.5)*(n-1),0,n-1.001),i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,h=(i,j)=>P.H[j*n+i];return((h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b-h0)*EX/1000};
// the whole globe behind it
{const g=new THREE.SphereGeometry(ER-4,256,160),p=g.attributes.position,uv=g.attributes.uv,M=new Float32Array(p.count*2),q=new THREE.Vector3();for(let i=0;i<p.count;i++){const lon=uv.getX(i)*360-180,lat=uv.getY(i)*180-90;geo(lon,lat,h0,q);q.y+=ER;q.multiplyScalar((ER-5)/ER);q.y-=ER;p.setXYZ(i,q.x,q.y,q.z);uv.setY(i,1-uv.getY(i));const f=cl(lat,-85,85)*D2;M.set([(lon+180)/360*128,(1-Math.asinh(Math.tan(f))/Math.PI)/2*128],i*2)}g.setAttribute('m',new THREE.BufferAttribute(M,2));
 const m=new THREE.Mesh(g,new THREE.ShaderMaterial({side:2,uniforms:{...U,day:{value:await tx('tex/earth-blue-marble.jpg')},nt:{value:await tx('tex/earth-night.jpg')}},vertexShader:VS,fragmentShader:FH+`uniform sampler2D day,nt;void main(){if(mc.x>73.02&&mc.x<89.98&&mc.y>45.02&&mc.y<57.98)discard;vec3 d=texture2D(day,uv_).rgb,l=texture2D(nt,uv_).rgb;d*=mix(1.,.55,smoothstep(.02,.14,d.b-d.r));gl_FragColor=vec4(haze(shade(d,un,clamp((l.r-.10)*1.7,0.,1.),1.,1.)),1.);}`}));m.frustumCulled=false;G.add(m);
 // air around the edge of the earth
 const at=new THREE.Mesh(new THREE.SphereGeometry(ER+190,128,96),new THREE.ShaderMaterial({side:1,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{cp:{value:new THREE.Vector3()},...U},vertexShader:'varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',fragmentShader:`varying vec3 w;uniform float night;uniform vec3 sun;void main(){vec3 d=normalize(w-cameraPosition),o=cameraPosition+vec3(0.,${ER}.,0.);float b=dot(o,d),h=length(o-d*b)-${ER}.;if(b>0.)h=length(o)-${ER}.;float oa=length(o)-${ER}.;float a=exp(-max(h,0.)/34.)*smoothstep(25.,160.,oa)*smoothstep(190.,120.,h);float s=pow(max(0.,dot(d,sun)),5.);vec3 c=mix(vec3(.30,.52,.95)*1.1+vec3(1.6,.8,.3)*s*2.,vec3(.07,.16,.38)*.9,night);gl_FragColor=vec4(c*a,1.);}`}));at.position.y=-ER;at.frustumCulled=false;at.renderOrder=2;G.add(at)}
// stars
{const n=2600,p=new Float32Array(n*3),c=new Float32Array(n*3);for(let i=0;i<n;i++){const a=hash(i,1)*6.283,z=hash(i,2)*2-1,r=Math.sqrt(1-z*z),k=.15+1.5*hash(i,3)**9;p.set([r*Math.cos(a)*3e4,z*3e4,r*Math.sin(a)*3e4],i*3);c.set([k*.9,k*.95,k],i*3)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('color',new THREE.BufferAttribute(c,3));const m=new THREE.Points(g,new THREE.PointsMaterial({size:2.0*H/1080,sizeAttenuation:false,vertexColors:true,depthWrite:false,transparent:true,blending:THREE.AdditiveBlending}));m.frustumCulled=false;m.renderOrder=1;G.add(m);G.stars=m}
// borders
const BJ=await(await fetch('tex/border.json')).json(),li=(l,h)=>l.map(p=>geo(p[0],p[1],h));
const hR=(lon,lat)=>{const p=P.R,x=((lon+180)/360*128-p.b[0])/(p.b[1]-p.b[0]),y=((1-Math.asinh(Math.tan(lat*D2))/Math.PI)/2*128-p.b[2])/(p.b[3]-p.b[2]),i=Math.round(cl(x)*(p.gw-1)),j=Math.round(cl(y)*(p.gh-1));return p.hh[j*p.gw+i]};
const ring=BJ.ring.map(p=>geo(p[0],p[1],hR(...p)+1800));
export const bd={core:ribbon(ring,{w:2.1,col:[3.4,1.35,.55],depth:false}),wide:ribbon(ring,{w:15,col:[.42,.10,.03],depth:false}),nb:new THREE.Group()};G.add(bd.core,bd.wide,bd.nb);
for(const l of BJ.nb){if(l.length<2)continue;const r=ribbon(li(l,3500),{w:1.1,col:[.13,.17,.24]});bd.nb.add(r)}
// a curtain of light that stands on the border
{const n=ring.length,V=new Float32Array(n*6),S=new Float32Array(n*4);ring.forEach((p,i)=>{const u=upAt(p),q=p.clone().addScaledVector(u,1);V.set([p.x,p.y,p.z,q.x,q.y,q.z],i*6);S.set([i/(n-1),0,i/(n-1),1],i*4)});const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(V,3));g.setAttribute('s',new THREE.BufferAttribute(S,2));const I=[];for(let i=0;i<n-1;i++)I.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2);g.setIndex(I);const u={head:{value:1},k:{value:0},h:{value:40}};
 bd.cur=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:u,side:2,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`attribute vec2 s;uniform float h;varying vec2 q;void main(){q=s;vec3 u=normalize(position+vec3(0.,${ER}.,0.));gl_Position=projectionMatrix*viewMatrix*vec4(position+u*s.y*h,1.);}`,fragmentShader:'uniform float head,k;varying vec2 q;void main(){if(q.x>head)discard;gl_FragColor=vec4(vec3(1.,.30,.09)*k*pow(1.-q.y,2.2)*(1.+5.*exp(-(head-q.x)*60.)*step(head,.995)),1.);}'}));bd.cur.u=u;bd.cur.frustumCulled=false;bd.cur.renderOrder=5;G.add(bd.cur)}
// a path through the air between two places
export function arc(a,b,hk,o){const A=geo(...a),B=geo(...b);A.y+=ER;B.y+=ER;const w=A.angleTo(B),p=[];for(let i=0;i<=90;i++){const u=i/90,q=A.clone().multiplyScalar(Math.sin((1-u)*w)/Math.sin(w)).addScaledVector(B,Math.sin(u*w)/Math.sin(w));q.setLength(ER+(o.h0||0)*(1-u)+4*hk*u*(1-u)+1);q.y-=ER;p.push(q)}const r=ribbon(p,o);G.add(r);return r}
export const gl=glows(400);G.add(gl.m);
