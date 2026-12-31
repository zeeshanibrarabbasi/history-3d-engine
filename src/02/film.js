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
 [B[0]+.45,[556,15,0],[300,13,0],[760,330,620],[300,0,10],42,34,560,'night','now',4],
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
 const past=ss(B[0]+1.6,B[0]+4.4,t),fut=ss(A[27]-.2,B[27]-.3,t);
 const br=ss(A[22]+.8,A[22]+1.5,t);
 const p=t<A[7]?1-past:key(t,[A[8]+1.6,0],[B[8]+.3,.20],[A[9]+3.1,.23],[B[9],.25],[A[10]-.1,.27],[B[10]+.1,.76],[A[14]+2.3,.76],[B[14]+.2,.43],[A[18],.40],[A[21]-.5,.52],[A[21]+2.6,1]);
 const q=t<A[7]?1-past:key(t,[A[21]-.5,0],[A[21]+2.6,.10],[A[26]-.2,.10],[B[26]+.2,.66],[A[27],.66],[B[27]-.2,1]);
 const old=t<A[7]?ss(B[0]+2.6,B[0]+4.8,t):1-ss(A[27]+.6,A[27]+3.4,t),md=t<A[7]?1-ss(B[0]+.5,B[0]+2.4,t):ss(A[28]-1.7,A[28]+1.7,t),dem=t<A[8]-.45?0:cl((t-A[8]-.2)/3.6);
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
  if(bn>0){const wet=si===23?1-ss(A[14]+3.4,B[14],t)*.75:1;g.updateMatrix();for(let j=0;j<6;j++)if(si===23){_v.set((hash(j,i)-.5)*14,9+j*15,(hash(i,j)-.5)*14+(i?0:12)).applyMatrix4(g.matrix);if(_v.y>3)flames(_v.x,_v.y,_v.z,8,20,bn*wet,t,j+i*9,14,j%2)}else flames(X+(hash(j,i)-.5)*16-(i?6:15),9+j*13*bn-dn*20,(i?31:-17)+(hash(i,j)-.5)*10,10,30,bn*wet*(j*.12<bn?1:0),t,j+i*9,18,j%2)}});
 if(si>=22&&si<=23){fI=ss(A[14]-.1,A[14]+.6,t)*(si===23?(1-ss(A[14]+3.4,B[14],t)*.8)*.5:.42);fP=[270,56,70]}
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
 WU.t.value=t;WU.rain.value=l.ra;WU.chop.value=l.ch;WU.amb.value=(.12+.5*l.am*(l.hor.r+l.hor.g+l.hor.b)/3+.07*l.si);const dy=t<A[2]?1-past:ss(A[26],B[27],t);WU.deep.value.copy(C('#0a3d52')).lerp(C('#0e6a92'),dy);WU.shal.value.copy(C('#2f8f8a')).lerp(C('#4fd0c4'),dy);
 rain.visible=l.ra>.01;RU.t.value=t;RU.a.value=l.ra;RU.cp.value.copy(cam.position).addScaledVector(cam.getWorldDirection(new THREE.Vector3()),190);
 FU.fc.value.copy(l.fc);FU.dn.value=l.dn;FU.hz.value=l.hz;FU.fh.value=l.fh;FU.cv.value=l.cv;FU.t.value=t;FU.fp.value.copy(fire.position);FU.fi.value=si===34?.02:si===20?.05:fI*.55;
 GU.ex.value=l.ex*(1+fl*.25)*(1-ss(DUR-.9,DUR-.05,t));GU.sh.value.setRGB(l.sh.x,l.sh.y,l.sh.z);GU.hi.value.setRGB(l.hi.x,l.hi.y,l.hi.z);GU.sa.value=l.sa;GU.co.value=l.co;GU.t.value=t%1;return cut||days>0}
const gh_=(x,z,p,q)=>x>coast(z)-6?gh(x,z)+.2:4.6+.0*z+(q>0?-.3*q:0);
