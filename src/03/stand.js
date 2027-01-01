// ================= version 3: everybody stands on something
// All people of a frame are collected first. Then each one is tied to what is under him: a deck (moves, rolls and pitches with the ship), or the real surface of
// the ground, a wall, fallen stones, a pier or a bridge. Who walks or runs gets his step from the way he has covered, so the planted foot never slides.
const SKM={march:9.36,carry:7.9,run:10.93,alexr:10.93,alexw:8.15,persw:6.0,herow:6.97},AIR={dive:1,cut:1,fall0:1,fallm:1,ears0:0,ride0:1},MQ=[],FOLK=[],STANDLOG=[];let OVER=0;
function man(k,x,y,z,ry,ph=0,s=1,rx=0,rz=0,o=0){if(!CR[k]){console.log('no man',k);return}MQ.push({k,x,y,z,ry,ph,s,rx,rz,o})}
// --- deck of a ship, in the ship's own measure
const DECK=(()=>{const a=[];for(let i=0;i<=28;i++){const X=-27+i*54/28,u=X/27;a.push(5.9+Math.pow(Math.abs(u),3)*(u<0?11:5))}return X=>{const f=cl((X+27)/54,0,1)*28,i=Math.min(27,Math.floor(f));return lp(a[i],a[i+1],f-i)}})();
const hullW=a=>5*Math.sqrt(Math.max(0,1-Math.pow(Math.abs(a/27),2.6)));
// --- the land exactly as it is drawn
const GX=[],GZ=[];for(let i=0;i<NX;i++)GX.push(wx(i/(NX-1)));for(let j=0;j<NY;j++)GZ.push(wy(j/(NY-1)));
const find=(A,v)=>{let a=0,b=A.length-2;while(a<b){const m=(a+b+1)>>1;if(A[m]<=v)a=m;else b=m-1}return a};
function landY(x,z){const i=find(GX,x),j=find(GZ,z),u=cl((x-GX[i])/(GX[i+1]-GX[i])),v=cl((z-GZ[j])/(GZ[j+1]-GZ[j])),k=j*NX+i,h=q=>lp_[q*3+1];return u+v<1?h(k)+(h(k+1)-h(k))*u+(h(k+NX)-h(k))*v:h(k+NX+1)+(h(k+NX)-h(k+NX+1))*(1-u)+(h(k+1)-h(k+NX+1))*(1-v)}
// --- stones, walls, bridges: triangles hit from above
const TRI=new Map();function triOf(g){let t=TRI.get(g);if(t)return t;const p=g.attributes.position,ix=g.index,n=ix?ix.count:p.count,a=new Float32Array(n*3);for(let i=0;i<n;i++){const k=ix?ix.getX(i):i;a[i*3]=p.getX(k);a[i*3+1]=p.getY(k);a[i*3+2]=p.getZ(k)}g.computeBoundingSphere();t={a,c:g.boundingSphere.center.clone(),r:g.boundingSphere.radius};TRI.set(g,t);return t}
const SOL=[];const st_im=new THREE.Matrix4(),st_v=new THREE.Vector3();
function solids(){SOL.length=0;const L=[];if(ancient.visible)L.push(wallI,twI);L.push(brI,rkI,gwI,mpI);if(rbI.visible)L.push(rbI);for(const I of L){if(I.visible===false&&I!==rkI&&I!==gwI&&I!==mpI)continue;const n=(I===rkI||I===gwI||I===mpI)?(kn[I.uuid]??-1)+1:I.count,t=triOf(I.geometry);for(let i=0;i<n;i++){const m=new THREE.Matrix4();I.getMatrixAt(i,m);const k=m.getMaxScaleOnAxis();if(k<.02)continue;st_v.copy(t.c).applyMatrix4(m);SOL.push({x:st_v.x,z:st_v.z,r:t.r*k,m,t,inv:null})}}
 if(ancient.temple.visible)ancient.temple.traverse(c=>{if(c.geometry&&!c.isInstancedMesh){c.updateWorldMatrix(true,false);const t=triOf(c.geometry);st_v.copy(t.c).applyMatrix4(c.matrixWorld);SOL.push({x:st_v.x,z:st_v.z,r:t.r*c.matrixWorld.getMaxScaleOnAxis(),m:c.matrixWorld,t,inv:null})}});
 if(HB.visible&&ancient.visible)HB.children.forEach(c=>{if(c.geometry&&!CU.includes(c)&&HB.scale.y>.9){c.updateWorldMatrix(true,false);SOL.push({x:0,z:0,r:1e9,m:c.matrixWorld,t:triOf(c.geometry),inv:null,big:1})}})}
const HITS=[];
function surf(x,z,hi,lo,o){HITS.length=0;const g=landY(x,z),wall=hi>34&&isl(x,z)>-30;if(g<=(wall?hi:hi+5)&&g>=(wall?lo:lo-6)&&g>-3.6)HITS.push(g);for(const q of SOL){const dx=x-q.x,dz=z-q.z;if(dx*dx+dz*dz>q.r*q.r)continue;if(q.big&&(x<-5||x>215||z>-130||z<-385))continue;q.inv??=q.m.clone().invert();const e=q.inv.elements,px=e[0]*x+e[8]*z+e[12],py=e[1]*x+e[9]*z+e[13],pz=e[2]*x+e[10]*z+e[14],dxl=e[4],dyl=e[5],dzl=e[6],a=q.t.a;
  for(let i=0;i<a.length;i+=9){const e1x=a[i+3]-a[i],e1y=a[i+4]-a[i+1],e1z=a[i+5]-a[i+2],e2x=a[i+6]-a[i],e2y=a[i+7]-a[i+1],e2z=a[i+8]-a[i+2],hx=dyl*e2z-dzl*e2y,hy=dzl*e2x-dxl*e2z,hz=dxl*e2y-dyl*e2x,d=e1x*hx+e1y*hy+e1z*hz;if(Math.abs(d)<1e-9)continue;const f=1/d,sx=px-a[i],sy=py-a[i+1],sz=pz-a[i+2],u=f*(sx*hx+sy*hy+sz*hz);if(u<0||u>1)continue;const qx=sy*e1z-sz*e1y,qy=sz*e1x-sx*e1z,qz=sx*e1y-sy*e1x,v=f*(dxl*qx+dyl*qy+dzl*qz);if(v<0||u+v>1)continue;const Y=f*(e2x*qx+e2y*qy+e2z*qz);if(Y<=hi&&Y>=lo)HITS.push(Y)}}
 let b=-1e9;for(const h of HITS)if(h>b)b=h;return b}
const st_e=new THREE.Euler(),st_mm=new THREE.Matrix4(),st_ml=new THREE.Matrix4(),st_qq=new THREE.Quaternion(),st_ps=new THREE.Vector3(),st_sc=new THREE.Vector3();
function flushMen(test){STANDLOG.length=0;FOLK.length=0;if(!MQ.length)return;solids();OVER=0;
 for(const m of MQ)m.d=Math.hypot(m.x-cam.position.x,m.y+5-cam.position.y,m.z-cam.position.z)*(cam.fov/32)/m.s;MQ.sort((a,b)=>a.d-b.d);
 for(const m of MQ){const S=SKM[m.k];let M=null,ph=m.ph;
  let sh=m.o&&m.o.sh;if(!sh&&!AIR[m.k]&&!(m.o&&m.o.mix!==undefined))for(const q of SHLOG){const dx=m.x-q.x,dz=m.z-q.z;if(dx*dx+dz*dz>800*q.s*q.s)continue;const C=Math.cos(q.hd),s_=Math.sin(q.hd),a=(dx*C-dz*s_)/q.s,b=(dx*s_+dz*C)/q.s;if(Math.abs(a)<25&&Math.abs(b)<hullW(a)+.9&&Math.abs(m.y-q.dy-DECK(a)*q.s)<5.5){sh=q;m.a=a;m.b=b;break}}
  if(sh){const a=m.o?m.o.a:m.a,w=Math.max(.3,hullW(a)-1.0),b=cl(m.o?m.o.b:m.b,-w,w),seat=m.o&&m.o.seat;st_ml.compose(st_ps.set(a,seat?m.o.seat:DECK(a)-.04,b),st_qq.setFromEuler(st_e.set(m.rx,m.ry-sh.hd,m.rz)),st_sc.setScalar(m.s/sh.s));M=st_mm.multiplyMatrices(sh.M,st_ml);if(S)ph=(a*Math.cos(m.ry-sh.hd)*sh.s/(S*m.s)+m.ph*0+100)%1}
  else if(m.o&&m.o.land){m.y=landY(m.x,m.z)-.03;if(S){const c=Math.cos(m.ry),s_=-Math.sin(m.ry);ph=(((m.x*c+m.z*s_)/(S*m.s)+m.ph)%1+1)%1}}
  else{const y0=m.y;if(S){const c=Math.cos(m.ry),s_=-Math.sin(m.ry),al=m.x*c+m.z*s_,la=-m.x*s_+m.z*c;ph=((al/(S*m.s)+la*.071)%1+1)%1}
   if(!AIR[m.k]&&!(m.o&&m.o.free)){const near=m.d<260;let y;if(near&&S){const c=Math.cos(m.ry),s_=-Math.sin(m.ry);let sum=0,n=0;for(let q=-8;q<=8;q++){const wt=Math.cos(q/9*Math.PI/2)**2,h=surf(m.x+c*q*.8,m.z+s_*q*.8,m.y+3.4,m.y-5);if(h>-1e8){sum+=h*wt;n+=wt}}y=n?sum/n:-1e9}else y=surf(m.x,m.z,m.y+3.2,m.y-5);
    if(y>-1e8){const jump=!S&&/^(laf|lap|tyr|ears)/.test(m.k)?cl(m.y-y-.15,0,.5):0;if(test)STANDLOG.push([m.k,+(m.y-y).toFixed(2),m.d|0]);m.y=y+jump-.03;if(m.o&&m.o.mix)m.y=lp(m.y,y0,m.o.mix)}else if(MODE!=='uw'&&!(m.o&&m.o.mix!==undefined)&&m.y<9&&!/^(herow|alexw|ears)/.test(m.k)&&landY(m.x,m.z)<-3.5)m.y=Math.min(m.y,-3.1);else if(test)STANDLOG.push([m.k,'NOTHING UNDER',m.x|0,m.y.toFixed(1),m.z|0,m.d|0])}}
  if(test){st_v.set(m.x,m.y+5,m.z);if(M)st_v.setFromMatrixPosition(M);const w=[+st_v.x.toFixed(2),+st_v.y.toFixed(2),+st_v.z.toFixed(2)];st_v.project(cam);FOLK.push([m.k,...w,+st_v.x.toFixed(3),+st_v.y.toFixed(3),st_v.z<1?Math.round(10*m.s/(m.d*m.s/(cam.fov/32))/(2*Math.tan(cam.fov*Math.PI/360))*1080):0,+ph.toFixed(3)])}
  const c=CR[m.k];let ok=false;const t=.5;if(!(c.length>1&&m.d>nearD))ok=c[0].add(m.x,m.y,m.z,m.ry,ph,m.s,m.rx,m.rz,t,M);if(!ok&&c[1])ok=c[1].add(m.x,m.y,m.z,m.ry,ph,m.s,m.rx,m.rz,t,M);if(!ok){OVER++;if(test)STANDLOG.push([m.k,'NO ROOM',m.d|0])}}
 MQ.length=0}
// how near the camera comes to a place during the whole shot: who would be in the way is left out from the first picture on, nobody vanishes later
let CSEG=[0,0,0,0];const camD=(x,z)=>{const[a,b,c,d]=CSEG,dx=c-a,dz=d-b,l=dx*dx+dz*dz,u=l?cl(((x-a)*dx+(z-b)*dz)/l):0;return Math.hypot(x-a-u*dx,z-b-u*dz)};
window.standAt=t=>{window.STEST=1;update(t);window.STEST=0;return STANDLOG.slice()};
window.folk=t=>{standAt(t);return FOLK.slice()};
window.camDist=(t,p)=>{standAt(t);return Math.hypot(cam.position.x-p[0],cam.position.y-p[1],cam.position.z-p[2])};
window.siAt=t=>{update(t);return curShot};
// people standing in each other, or in a thing (a ray from the side at hip height would be dear: the altar, logs and posts are tested as circles)
window.crush=t=>{standAt(t);const F=FOLK.filter(m=>m[6]>70&&Math.abs(m[4])<1.05&&Math.abs(m[5])<1.05),r=[];for(let i=0;i<F.length;i++)for(let j=i+1;j<F.length;j++){const a=F[i],b=F[j];if(Math.abs(a[2]-b[2])<5&&Math.hypot(a[1]-b[1],a[3]-b[3])<1.9&&!/four|ride/.test(a[0]+b[0]))r.push([a[0]+'/'+b[0],a[1]|0,a[3]|0,+Math.hypot(a[1]-b[1],a[3]-b[3]).toFixed(1),a[6]])}
 for(const[I,rad]of[[pdI,2.9],[poI,1.3],[lgI,1.2]]){const n=(kn[I.uuid]??-1)+1;for(let i=0;i<n;i++){const m=new THREE.Matrix4();I.getMatrixAt(i,m);const e=m.elements,k=m.getMaxScaleOnAxis();for(const a of F){if(Math.hypot(a[1]-e[12],a[3]-e[14])<rad*k+.7&&Math.abs(a[2]-e[13])<9)r.push([a[0]+'/thing',a[1]|0,a[3]|0,0,a[6]])}}}return r};
