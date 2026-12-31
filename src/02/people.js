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
