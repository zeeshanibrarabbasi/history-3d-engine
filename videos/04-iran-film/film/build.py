"""film.js = the map, cut mountain and aircraft of the hook, set to the full script, plus the new rooms"""
s=open('scene.js').read()
def r(a,b,n=1):
    global s
    assert a in s,a[:110];s=s.replace(a,b)
i=s.index("// ---- cut moments");j=s.index("const mapH=path(")
head=open('film/head.js').read()
s=s[:i]+head+s[s.index("\n",j)+1:]
s=s.replace("from'./lib.js'","from'../lib.js'").replace("from'./ground.js'","from'../ground.js'").replace("from'./sky.js'","from'../sky.js'")
# hall built by the shared builder
a=s.index("// the hall: nobody outside");b=s.index("G.fog=new THREE.FogExp2");s=s[:a]+"const HX=hall({sc:M1}),HL=HX.g;HL.position.set(0,HY,0);SEC.add(HL);const ha=new THREE.AmbientLight(0x31404f,.3);HL.add(ha);\n"+s[b:]
# strikes: generic list, no arcs of the hook
a=s.index("// ---- paths of the strike");b=s.index("// ---- aircraft");s=s[:a]+open('film/strikes.js').read()+s[b:]
a=s.index("// ---- mountain camera");s=s[:a]+open('film/main.js').read()
# face of the cut: night
r("*(vec3(3.2,2.1,1.25)*d*sunk+vec3(.16,.20,.30))","*(vec3(.62,.84,1.3)*d*sunk*.55+vec3(.07,.095,.17))")
r("c+=al*vec3(1.5,1.05,.6)*lit*(60./(hl*hl*.12+60.))","c+=al*vec3(2.6,1.75,.9)*lit*(60./(hl*hl*.055+60.))")
open('film/film.js','w').write(s)
g=open('ground.js').read()
def q(a,b):
    global g
    assert a in g,a[:90];g=g.replace(a,b)
if 'XR' not in g:
    q("mk:{value:1}};","mk:{value:1},XR:{value:new THREE.Vector4(1,1,0,0)},xo:{value:new THREE.Vector3()},xa:{value:new THREE.Vector3()},xn:{value:new THREE.Vector3()}};")
    q("uniform vec4 hz,cn;","uniform vec4 hz,cn,XR;uniform vec3 xo,xa,xn;")
    q("void cut(){","float xr(){if(XR.w<=0.)return 0.;vec3 ray=wp-cameraPosition;float dn=dot(ray,xn);if(dn>-1e-6)return 0.;if(dot(wp-xo,xn)<-.004)return 0.;float k=dot(xo-cameraPosition,xn)/dn;vec3 P=cameraPosition+ray*k-xo;vec2 q=vec2(dot(P,xa),P.y)/"+"${(EX/1000).toFixed(5)}"+";float n=texture(n3,vec3(q*.0035,.3)).r*.6+texture(n3,vec3(q*.013,.6)).r*.4;float d=length((q-vec2(0.,-62.))/XR.xy)+(n-.5)*.42;return (1.-smoothstep(1.-XR.z,1.,d))*XR.w;}\nvoid cut(){")
    q("void main(){cut();vec4 q=texture2D(ns,uv_);","void main(){cut();{float a=xr(),j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+t*7.31);if(j<a)discard;}vec4 q=texture2D(ns,uv_);")
    q("export const G=new THREE.Scene();","export const G=new THREE.Scene(),PR={};")
    q("const P={};for(const n of'RTISN')P[n]=await load(n);U.iran.value=await tx('tex/iran.png');","const P=PR;for(const n of'RTISN')P[n]=await load(n);U.iran.value=await tx('tex/iran.png');")
    g=g.replace("tx(`tex/","tx(`/tex/").replace("bin(`tex/","bin(`/tex/").replace("tx('tex/","tx('/tex/").replace("bin('tex/","bin('/tex/").replace("fetch('tex/","fetch('/tex/")
    open('ground.js','w').write(g)
l=open('lib.js').read().replace("bin('tex/n3.bin'","bin('/tex/n3.bin'");open('lib.js','w').write(l)
k=open('sky.js').read()
if 'hk' not in k:
    k=k.replace("const BU={...CU,bt:{value:0}};","const BU={...CU,bt:{value:0},sea:{value:0},hk:{value:1}};").replace("uniform float bt;\n","uniform float bt,sea,hk;\n")
    assert "hot=exp(-bt*1.05)" in k
    k=k.replace("hot=exp(-bt*1.05)","hot=bt<=0.?0.:exp(-bt*.62*hk)").replace("float R0(){return ","float R0(){return bt<=0.?.01:").replace("-bt*.20+.45*exp(-bt*4.)","-bt*.13*hk+.45*exp(-bt*4.)")
    k=k.replace("vec2 mp(vec3 p){","vec2 mp(vec3 p){if(bt<=0.)return vec2(0.);").replace("float cs=520.+","float cs=sea>.5?-1e5:520.+").replace("if(d.y<hl)bg=","if(d.y<hl&&sea<.5)bg=")
    k=k.replace("export function blast(cam,t,bt,j,dst){","export function blast(cam,t,bt,j,dst,sea=0,hk=1){BU.sea.value=sea;BU.hk.value=hk;").replace("float sh=exp(-pow((h2-sr)","float sh=(bt>0.?1.:0.)*exp(-pow((h2-sr)")
    open('sky.js','w').write(k)
