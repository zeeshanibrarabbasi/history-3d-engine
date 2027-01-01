"""Posed, dressed ancient soldiers from the CC0 MakeHuman body. Writes people.bin + people.json."""
import json,math,re,numpy as np,sys
from scipy.spatial import cKDTree
import fast_simplification as fs
V=[];G={};cur=None
for l in open('base.obj'):
    if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '):cur=l.split()[1];G.setdefault(cur,[])
    elif l.startswith('f '):
        f=[int(x.split('/')[0])-1 for x in l.split()[1:]]
        for k in range(1,len(f)-1):G[cur].append([f[0],f[k],f[k+1]])
V=np.array(V)
def tgt(n,w):
    for l in open(n):
        if l[0]!='#' and l.strip():
            a=l.split();V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
tgt('caucasian-male-young.target',1);tgt('universal-male-young-averagemuscle-averageweight.target',1);tgt('universal-male-young-maxmuscle-averageweight.target',.55);tgt('male-young-averagemuscle-averageweight-idealproportions.target',.6)
sk=json.load(open('default.mhskel'));J={k:V[i].mean(0) for k,i in sk['joints'].items()}
def jh(b):return J[sk['bones'][b]['head']]
def jt(b):return J[sk['bones'][b]['tail']]
W=json.load(open('default_weights.mhw'))['weights']
def seg(b):
    s='L' if b.endswith('.L') else 'R' if b.endswith('.R') else ''
    if b.startswith(('upperarm',)):return 'ua'+s
    if b.startswith('lowerarm'):return 'la'+s
    if b.startswith(('wrist','metacarpal','finger1-1')):return 'ha'+s
    m=re.match(r'finger(\d)-(\d)',b)
    if m:return ('f' if m[1]!='1' else 't')+m[2]+s
    if b.startswith('upperleg'):return 'ul'+s
    if b.startswith('lowerleg'):return 'll'+s
    if b.startswith(('foot','toe')):return 'fo'+s
    if b in('root','spine05') or b.startswith('pelvis'):return 'pe'
    if b.startswith(('spine','clavicle','shoulder','breast')):return 'to'
    return 'he'
SG=['pe','to','he']+[a+s for a in('ua','la','ha','f1','f2','f3','t2','t3','ul','ll','fo') for s in'LR'];ix={s:i for i,s in enumerate(SG)}
Wm=np.zeros((len(V),len(SG)))
for b,l in W.items():
    for i,w in l:Wm[i,ix[seg(b)]]+=w
body=np.array(G['body']);used=np.unique(body);Wm/=np.maximum(Wm.sum(1,keepdims=True),1e-9)
O={'pe':jh('spine05'),'to':jh('spine04'),'he':jh('neck01')}
for s in'LR':O.update({'ua'+s:jh('upperarm01.'+s),'la'+s:jh('lowerarm01.'+s),'ha'+s:jh('wrist.'+s),'f1'+s:jh('finger3-1.'+s),'f2'+s:jh('finger3-2.'+s),'f3'+s:jh('finger3-3.'+s),'t2'+s:jh('finger1-2.'+s),'t3'+s:jh('finger1-3.'+s),'ul'+s:jh('upperleg01.'+s),'ll'+s:jh('lowerleg01.'+s),'fo'+s:jh('foot.'+s)})
PAR={'to':'pe','he':'to'}
for s in'LR':PAR.update({'ua'+s:'to','la'+s:'ua'+s,'ha'+s:'la'+s,'f1'+s:'ha'+s,'f2'+s:'f1'+s,'f3'+s:'f2'+s,'t2'+s:'ha'+s,'t3'+s:'t2'+s,'ul'+s:'pe','ll'+s:'ul'+s,'fo'+s:'ll'+s})
nz=lambda v:np.array(v,float)/np.linalg.norm(v)
BD={}
for s in'LR':BD.update({'ua'+s:nz(O['la'+s]-O['ua'+s]),'la'+s:nz(O['ha'+s]-O['la'+s]),'ha'+s:nz(O['f1'+s]-O['ha'+s]),'ul'+s:nz(O['ll'+s]-O['ul'+s]),'ll'+s:nz(O['fo'+s]-O['ll'+s]),'fo'+s:nz([0,0,1])})
def rot(ax,a):
    ax=nz(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def between(a,b):
    v=np.cross(a,b);c=float(a@b)
    if np.linalg.norm(v)<1e-6:return np.eye(3)
    return rot(v,math.atan2(np.linalg.norm(v),c))
# floor and unit height
H0=V[used][:,1].min();H1=V[used][:,1].max();print('height dm',H1-H0)
def normals(v,f):
    n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):np.add.at(n,f[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
N0=np.zeros_like(V);N0[:]=normals(V,body)
C=lambda h:(np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.)**2.2
SKIN,BRZ,LIN,RED,CRIM,LEA,IRON,WOOD,HAIR=map(C,('#b27c57','#c48a3c','#d8c9a6','#8c2018','#6e1712','#5a3a22','#8d9196','#6d472a','#30201a'))
# clothes cut from the body itself (bind pose)
def shell(mask,off,smooth=0,keep=None):
    f=body[mask[body].all(1)];u=np.unique(f);m=-np.ones(len(V),int);m[u]=np.arange(len(u));f=m[f];v=V[u]+0;w=Wm[u];n=N0[u]
    if smooth:
        import scipy.sparse as sp
        e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(u),)*2).tocsr();A.data[:]=1;D=np.asarray(A.sum(1)).ravel()
        for _ in range(smooth):v=.4*v+.6*(A@v)/D[:,None]
        n=normals(v,f)
    return v+n*off,f,w
Y=V[:,1];tw=Wm[:,ix['to']]+Wm[:,ix['pe']]
shY=O['uaL'][1];wy=O['pe'][1]
m_cu=(tw+Wm[:,ix['ulL']]+Wm[:,ix['ulR']]+Wm[:,ix['uaL']]+Wm[:,ix['uaR']]>.55)&(Y<shY+1.05)&(Y>wy-.55)&(np.abs(V[:,0])<abs(O['uaL'][0])+.25)&(Wm[:,ix['he']]<.55)
CU=shell(m_cu,.20,14)
def arm_t(s,seg_,a,b):
    p0,p1=O[seg_[0]+s],O[seg_[1]+s];d=p1-p0;t=((V-p0)@d)/(d@d);return (Wm[:,ix[seg_[0]+s]]>.35)&(t>a)&(t<b)
SL=[shell(arm_t(s,('ua','la'),-.35,.62),.26,6) for s in'LR']
GR=[shell((Wm[:,ix['ll'+s]]>.5)&(((V-O['ll'+s])@BD['ll'+s])>.2)&(((V-O['ll'+s])@BD['ll'+s])<3.6),.13,4) for s in'LR']
BO=[shell(((Wm[:,ix['fo'+s]]>.35)|((Wm[:,ix['ll'+s]]>.3)&(((V-O['ll'+s])@BD['ll'+s])>3.0))),.13,10) for s in'LR']
hc=np.array([0,O['he'][1]+1.75,O['he'][2]+.55]);hv=V[used][Wm[used][:,ix['he']]>.9];hc=np.array([0,(hv[:,1].max()+hv[:,1].min())/2+.25,(hv[:,2].max()+hv[:,2].min())/2-.12]);hr=np.array([(hv[:,0].max()-hv[:,0].min())/2,hv[:,1].max()-hc[1],(hv[:,2].max()-hv[:,2].min())/2-.1]);print('head',hc,hr)
_b=V[used][(tw[used]>.6)&(np.abs(V[used][:,1]-wy)<.3)];wR=[(np.ptp(_b[:,0]))/2+.26,(np.ptp(_b[:,2]))/2+.22,(_b[:,2].max()+_b[:,2].min())/2];print('waist',wR)
_hy=V[:,1]-hc[1];_hz=V[:,2]-hc[2]
_ax=np.abs(V[:,0]);BE=shell((Wm[:,ix['he']]>.5)&(_hy<-.30)&(_hy>-1.25)&(_hz>.05)&~((_ax<.30)&(_hy>-.60)&(_hz>.75))&~((_hy>-.52)&(_ax<.62)&(_hz>.55)),.13,2)
HR=shell((Wm[:,ix['he']]>.6)&((_hy>.40)|((_hz<.12)&(_hy>-.30))|((_hz<-.35)&(_hy>-.75)))&~((_hz>.35)&(_hy<.42)),.14,1)
class Mesh:
    def __init__(s):s.v=[];s.f=[];s.c=[];s.r=[];s.k=0
    def add(s,v,f,c,ro,me=0):
        v=np.asarray(v,float);n=len(v);c=np.broadcast_to(np.asarray(c,float),(n,3));s.v.append(v);s.f.append(np.asarray(f,int)+s.k);s.c.append(c);s.r.append(np.stack([np.broadcast_to(ro,n),np.broadcast_to(me,n)],1));s.k+=n
    def out(s):s.parts=[(len(a),len(b)) for a,b in zip(s.v,s.f)];return np.vstack(s.v),np.vstack(s.f),np.vstack(s.c),np.vstack(s.r),s.parts
def grid(P,wrap=False):
    a,b=P.shape[:2];f=[]
    for i in range(a-1):
        for j in range(b if wrap else b-1):
            q=(j+1)%b;f+=[[i*b+j,(i+1)*b+j,i*b+q],[i*b+q,(i+1)*b+j,(i+1)*b+q]]
    return P.reshape(-1,3),np.array(f)
def tube(p,q,r0,r1,n=8,cap=True):
    d=nz(np.subtract(q,p));a=nz(np.cross(d,[.3,.1,.9]));b=np.cross(d,a);R=[]
    for P,r in((p,r0),(q,r1)):R.append([np.array(P)+r*(math.cos(t)*a+math.sin(t)*b) for t in np.arange(n)*2*math.pi/n])
    v,f=grid(np.array(R),True)
    if cap:v=np.vstack([v,p,q]);k=len(v);f=np.vstack([f,[[j,(j+1)%n,k-2] for j in range(n)],[[n+(j+1)%n,n+j,k-1] for j in range(n)]])
    return v,f
def disc(c,nrm,r,dome,n=40,rings=9):
    nrm=nz(nrm);a=nz(np.cross([0,1,0],nrm));b=np.cross(nrm,a);P=[]
    for i in range(rings+1):
        k=i/rings;P.append([np.array(c)+nrm*dome*(1-k*k)+r*k*(math.cos(t)*a+math.sin(t)*b) for t in np.arange(n)*2*math.pi/n])
    P=np.array(P);v,f=grid(P,True);k=np.repeat(np.arange(rings+1)/rings,n);t=np.tile(np.arange(n)*2*math.pi/n,rings+1);return v,f,k,t
def build(P):
    """P: dict with dirs for limbs (x = soldier's left, y up, z forward), lean, props."""
    R={'pe':rot([0,1,0],P.get('hip',0))@rot([1,0,0],P.get('plean',0))};R['to']=rot([0,1,0],P.get('tw',0))@rot([1,0,0],P.get('lean',0));R['he']=rot([0,1,0],P.get('look',0))@rot([1,0,0],P.get('nod',0))
    for s in'LR':
        for g in('ua','la','ul','ll'):
            d=P.get(g+s);R[g+s]=between(BD[g+s],nz(d)) if d is not None else R[PAR[g+s]]
            if g=='ua' and P.get('tw'+s):R[g+s]=rot(nz(d),P['tw'+s])@R[g+s]
            if g=='la':
                dd=R[g+s]@BD[g+s];tg=np.array(P.get('th'+s,[0,1,0] if abs(dd[1])<.72 else [0,0,1]),float);tg=nz(tg-(tg@dd)*dd);kk=R[g+s]@nz(jh('finger2-1.'+s)-jh('finger5-1.'+s));kk=nz(kk-(kk@dd)*dd);an=math.atan2(np.cross(kk,tg)@dd,kk@tg);RH_=rot(dd,an)@R[g+s];R[g+s]=rot(dd,an*.55)@R[g+s];P['_h'+s]=RH_
        R['ha'+s]=P.get('_h'+s,R['la'+s])
        if P.get('ha'+s) is not None:R['ha'+s]=between(R['ha'+s]@BD['ha'+s],nz(P['ha'+s]))@R['ha'+s]
        R['fo'+s]=rot([1,0,0],P.get('fo'+s,0))
        kn=nz(jh('finger5-1.'+s)-jh('finger2-1.'+s));pd=np.cross(kn,BD['ha'+s]);tt=jt('finger1-3.'+s)-O['ha'+s];sg=1 if np.cross(kn,BD['ha'+s])@(tt-(tt@BD['ha'+s])*BD['ha'+s]-(tt@kn)*kn)>0 else -1
        cu=P.get('cu'+s,1.0)
        for k,g in enumerate(('f1','f2','f3')):R[g+s]=R['ha'+s]@rot(kn,sg*cu*(.95,2.15,2.9)[k])
        for k,g in enumerate(('t2','t3')):R[g+s]=R['ha'+s]@rot(BD['ha'+s],-sg*(1 if s=='L' else 1)*cu*(.25,.45)[k])
    T={'pe':O['pe']+np.array(P.get('off',[0,0,0]))}
    for b in SG:
        if b in PAR:pa=PAR[b];T[b]=T[pa]+R[pa]@(O[b]-O[pa])
    def skin(v,w):
        o=np.zeros_like(v)
        for b,i in ix.items():
            k=w[:,i]
            if k.max()>0:o+=k[:,None]*((v-O[b])@R[b].T+T[b])
        return o
    M=Mesh();v=skin(V[used],Wm[used]);m=-np.ones(len(V),int);m[used]=np.arange(len(used));bf=m[body]
    col=np.tile(SKIN,(len(used),1));hd=Wm[used][:,ix['he']]>.5;hb=V[used];beard=hd&(hb[:,1]<hc[1]-.42)&(hb[:,2]>hc[2]-.2)&P.get('beard',True);bcol=C(P['hc']) if P.get('hc') else HAIR;col[beard]=col[beard] if P.get('fullb') else col[beard]*(1 if P.get('kit')=='worker' else .86)+HAIR*(0 if P.get('kit')=='worker' else .14);br=hd&(np.abs(hb[:,1]-(hc[1]+.14))<.03)&(hb[:,2]>hc[2]+.75)
    # hidden under clothes: drop those faces
    hid=(m_cu[used]&(not P.get('bare')))|((Wm[used][:,ix['pe']]>.45))|((Wm[used][:,ix['ulL']]+Wm[used][:,ix['ulR']]>.4)&(V[used][:,1]>O['ulL'][1]-2.9));kf=~hid[bf].all(1)|bool(P.get('bare') or P.get('nohide'));M.add(v,bf[kf],col,.55)
    for s,g in(('l',0),('r',0)):
        for part,c in((f'helper-{s}-eye',C('#cfc7bb')),):
            if part in G:
                e=np.array(G[part]);u=np.unique(e);q=-np.ones(len(V),int);q[u]=np.arange(len(u));wv=np.zeros((len(u),len(SG)));wv[:,ix['he']]=1;z=V[u];cc=np.tile(c,(len(u),1));fr=z[:,2]>z[:,2].max()-.035;cc[fr]=C('#1c120c');M.add(skin(z,wv),q[e],cc,.25)
    kit=P.get('kit','mac');cloth=CRIM if kit!='worker' else C('#8a7350');
    if kit=='tyr':cloth=C('#5b2a6b')
    if P.get('clothc'):cloth=C(P['clothc'])
    if kit!='worker':
        a,f,w=CU;c=np.tile(LIN,(len(a),1));yy=a[:,1]
        if kit=='alex':c=np.where((c==LIN).all(1)[:,None],BRZ,c);M.add(skin(a,w),f,c,np.where((c==BRZ).all(1),.28,.75),np.where((c==BRZ).all(1),.95,0))
        elif kit=='tyr':c=np.where((c==LIN).all(1)[:,None],C('#7a6a58'),c);M.add(skin(a,w),f,c,.7,.05)
        else:M.add(skin(a,w),f,c,.8)
        for a,f,w in GR:M.add(skin(a,w),f,BRZ,.32,.9)
    elif not P.get('bare'):
        a,f,w=CU;M.add(skin(a,w),f,cloth,.9)
    if not P.get('bare'):
        for a,f,w in SL:M.add(skin(a,w),f,cloth,.9)
    FL=[]
    for a,f,w in ([] if P.get('barefoot') else BO):
        q=skin(a,w);M.add(q,f,LEA,.8);FL.append(q[:,1].min())
        lo=a[:,1]<a[:,1].min()+.42;pz=a[lo];cz=np.linspace(pz[:,2].min()-.04,pz[:,2].max()+.04,14);L_=[];R_=[]
        for z in cz:
            n_=pz[np.abs(pz[:,2]-z)<.34];L_.append([n_[:,0].min()-.02,z]);R_.append([n_[:,0].max()+.02,z])
        ol=np.array(L_+R_[::-1]);cx=ol.mean(0);ol=cx+(ol-cx)*1.0;y0=a[:,1].min();m_=len(ol);vv=np.vstack([np.c_[ol[:,0],np.full(m_,y0+.30),ol[:,1]],np.c_[ol[:,0],np.full(m_,y0-.10),ol[:,1]],[[cx[0],y0-.10,cx[1]],[cx[0],y0+.30,cx[1]]]]);ff=[]
        for q_ in range(m_):n_=(q_+1)%m_;ff+=[[q_,n_,m_+q_],[n_,m_+n_,m_+q_],[m_+q_,m_+n_,2*m_],[n_,q_,2*m_+1]]
        ff=np.array(ff);tv=vv[ff[0]]
        if np.cross(tv[1]-tv[0],tv[2]-tv[0])@(tv.mean(0)-np.r_[cx[0],y0,cx[1]])<0:ff=ff[:,::-1]
        sw_=np.zeros((len(vv),len(SG)));sw_[:,ix['foL' if cx[0]>0 else 'foR']]=1;q=skin(vv,sw_);M.add(q,ff,LEA*.45,.9);FL.append(q[:,1].min())
    # tunic skirt that follows the legs
    ph=P.get('seed',0);n=72;rg=9;top=wy+.05;L=P.get('sk',4.0 if kit!='worker' else 4.5);c0=O['pe']
    def skirt(L,ex,fold,rg,lo=0):
        Pn=np.zeros((rg,n,3))
        for i in range(rg):
            k=i/(rg-1);y=top-L*k
            for j in range(n):
                t=j*2*math.pi/n;d=np.array([math.cos(t),0,math.sin(t)]);b=np.array([0,y,wR[2]]);rr=1/math.sqrt((math.cos(t)/(wR[0]+.42*k))**2+(math.sin(t)/(wR[1]+.40*k))**2);hang=R['pe']@(b-O['pe'])+T['pe']
                r=rr
                for s in'LR':
                    A=T['ul'+s];B=T['ll'+s];yy=hang[1]
                    if A[1]-B[1]>.2:
                        q=np.clip((A[1]-yy)/(A[1]-B[1]),0,1);cc=A+(B-A)*q;dx=(cc-hang)*[1,0,1];m_=max(0.,min(1.,(k*L-.25)/1.1));r=max(r,rr+(dx@d+.94-.10*q-rr)*m_)
                r+=ex+fold*k*(math.sin(t*9+ph)+.6*math.sin(t*14+ph*2+k*2))
                Pn[i,j]=hang+d*r
        return Pn
    Q=skirt(L,.06,.10,rg);v_,f_=grid(Q,True);M.add(v_,f_,cloth,.92);ax_=Q.mean(1,keepdims=True);M.add((ax_+(Q-ax_)*.965).reshape(-1,3),f_[:,::-1],cloth*.5,.95)
    if kit=='worker' and not P.get('bare'):
        bl=skirt(.62,.10,0,2);bl[1]=bl[0]-[0,.5,0];bl[:,:,1]+=.34;v_,f_=grid(bl,True);M.add(v_,f_,C(P.get('beltc','#4a2f1c')),.6)
    if kit!='worker':
        Q=skirt(1.95,.13,.02,5)
        for g_ in range(12):
            jj=[(g_*6+q)%n for q in range(6)];st_=Q[:,jj].copy();v_,f_=grid(st_[:5]);M.add(v_,f_,LIN*(.9 if kit!='tyr' else .55),.8);d_=st_[3:5].copy();d_[:,:,0]+=0;out=(d_-(T['pe']))*[1,0,1];d_+=.03*out/np.maximum(np.linalg.norm(out,axis=2,keepdims=True),1e-6);v_,f_=grid(d_);M.add(v_,f_,BRZ if kit!='mac' else RED,.5,.6 if kit!='mac' else 0)
        bl=skirt(.62,.10,0,2);bl[1]=bl[0]-[0,.62,0];bl[:,:,1]+=.40;v_,f_=grid(bl,True);M.add(v_,f_,LEA,.6)
    hT=lambda p:(np.asarray(p)-O['he'])@R['he'].T+T['he']
    if P.get('helm',True) and kit!='worker':
        hcx=BRZ if kit=='mac' else C('#b9b3a4') if kit=='tyr' else C('#d8c07a');n2=40;PP=[]
        for i in range(15):
            a=i/14*1.72
            row=[]
            for j in range(n2):
                t=j*2*math.pi/n2;x=math.sin(min(a,1.57))*math.cos(t);z=math.sin(min(a,1.57))*math.sin(t);y=math.cos(a);s=1.13;p=np.array([x*hr[0]*s,y*(hr[1]+.12)*1.06,z*hr[2]*s])
                if i<9:pk=math.cos(i/9*math.pi/2)**2;p[1]+=pk*(.42 if not P.get('crest') else .10);p[2]+=pk*(.40 if not P.get('crest') else .05)      # Phrygian peak leaning forward
                if i>=13:p[0]*=1.10+.05*(i-13);p[2]*=1.10+.09*(i-13)      # brim
                if i>=12 and z<-.35:p[1]-=.34*(i-11)*(-z-.35)                # neck guard
                row.append(hc+p)
            PP.append(row)
        v_,f_=grid(np.array(PP),True);cc=np.tile(hcx,(len(v_),1));cc[13*n2:]=hcx*.6;M.add(hT(v_),f_,cc,.30,.92);M.add(hT(hc+(v_-hc)*.96),f_[:,::-1],LEA*.4,.9)
        for sx in(1,-1):
            pp=[]
            for i in range(7):
                k=i/6;w=.52*(1-.35*k)*(1 if k<.8 else .8);row=[]
                for j in range(5):
                    zz=.34+(j/4-.5)*2*w+k*.18;a=math.asin(min(.98,abs(zz)/(hr[2]*1.2)));row.append(hc+np.array([sx*(hr[0]*1.12*math.cos(a)*(1-.20*k)),-.12-k*1.28,zz]))
                pp.append(row)
            v_,f_=grid(np.array(pp));M.add(hT(v_),f_,hcx*.92,.34,.9);M.add(hT(v_-[sx*.05,0,0]),f_[:,::-1],hcx*.4,.6,.5)
        if P.get('crest',0):
            cr=C('#a3241a') if P['crest']==1 else C('#e8e1d2');pp=[]
            for i in range(26):
                a=-.55+i/25*2.55;y,z=math.cos(a),-math.sin(a);b=hc+np.array([0,y*(hr[1]+.3)+.12,z*(hr[2]+.18)+.05]);d=nz([0,y+.25,z]);h=(1.0-.30*abs(a-.5)/1.3)*min(1,(i+2)/6)+.05*math.sin(i*2.4)
                pp.append([b+[.10,0,0],b+d*h*.55+[.26,0,0],b+d*h+[.03,0,0],b+d*h-[.03,0,0],b+d*h*.55-[.26,0,0],b-[.10,0,0]])
            v_,f_=grid(np.array(pp));M.add(hT(v_),f_,np.tile(np.array([cr*.55,cr,cr*1.15,cr*1.15,cr,cr*.55]),(26,1)),.95);M.add(hT(v_),f_[:,::-1],cr*.6,.95)
    else:
        a,f,w=HR;q=np.sin(a[:,0]*23)*np.sin(a[:,1]*19+a[:,2]*17)*.035;M.add(skin(a+q[:,None]*(a-hc),w),f,C(P['hc']) if P.get('hc') else HAIR if P.get('hair',P.get('seed',0))%2<1 else C('#4a3222'),.9)
    if P.get('fullb'):
        a,f,w=BE;yy=np.clip((hc[1]-.62-a[:,1])/.5,0,1);a=a+np.stack([0*yy,-.42*yy,.20*yy],1)+(np.sin(a[:,0]*31)*np.sin(a[:,1]*27+a[:,2]*21)*.05)[:,None]*[1,.4,1];M.add(skin(a,w),f,C(P['hc']) if P.get('hc') else HAIR,.95)
    if P.get('cloak'):
        cc=CRIM if kit=='mac' else C('#5b2a6b') if kit=='tyr' else C('#7d1420');wind=P['cloak'];cc=C(P['cloakc']) if P.get('cloakc') else cc;pp=[];a0=(T['uaL']+T['uaR'])/2;bk=R['to']@np.array([0,0,-1.]);sd=R['to']@np.array([1.,0,0]);nx=33;ny=22;LL=P.get('clen',9.2)
        for i in range(ny):
            k=i/(ny-1);row=[]
            for j in range(nx):
                u=j/(nx-1)*2-1;wd=(2.05+.75*k)*(1-.1*k);fold=.20*(.3+k)*math.sin(u*13+ph+k*1.6)+.12*k*math.sin(u*23+ph*3);e=abs(u)
                p=a0+sd*u*wd+np.array([0,.62-.50*e**2-k*LL*(1-.05*wind),0])+bk*(1.62-.75*e**3+fold+k**1.4*wind*2.6+.35*k*math.sin(k*5+ph+u*2)*wind)
                row.append(p)
            pp.append(row)
        v_,f_=grid(np.array(pp));M.add(v_,f_,cc,.93);M.add(v_-bk*.04,f_[:,::-1],cc*.6,.95);
        for sx in(1,-1):v_,f_=disc(a0+sd*sx*1.35+R['to']@np.array([0,.25,.95]),R['to']@np.array([0,.2,1]),.24,.1,12,2)[:2];M.add(v_,f_,BRZ,.3,.9)
    hand=lambda s:T['f1'+s]+R['ha'+s]@((O['f2'+s]-O['f1'+s])*.4)
    if P.get('spear'):
        h=hand('R');d=nz(P['spear']);l=P.get('slen',19);a=h-d*P.get('sdn',8.2);b=a+d*l;v_,f_=tube(a,b,.17,.11,8);M.add(v_,f_,WOOD,.7);v_,f_=tube(b-d*.2,b+d*.75,.24,.16,6);M.add(v_,f_,IRON,.35,.9);v_,f_=tube(b+d*.7,b+d*2.1,.36,.0,4);M.add(v_,f_,IRON*1.2,.25,.95);v_,f_=tube(a,a-d*.9,.2,.03,6);M.add(v_,f_,BRZ,.4,.9)
    if P.get('sword'):
        h=hand('R');d=nz(P['sword']);v_,f_=tube(h-d*.6,h+d*.5,.13,.13,8);M.add(v_,f_,LEA,.7);SL_=P.get('swl',5.2);sd=nz(np.cross(d,[0,1,.2]));pp=[[h+d*(.5+q*SL_)+sd*w*.30,h+d*(.5+q*SL_)+np.cross(sd,d)*.06,h+d*(.5+q*SL_)-sd*w*.30,h+d*(.5+q*SL_)-np.cross(sd,d)*.06] for q,w in((0,.8),(.4,.75),(.75,1.05),(1,.05))];v_,f_=grid(np.array(pp),True);M.add(v_,f_,IRON*1.3,.18,.98)
    if P.get('shield') is not None:
        s='L';nr=nz(P['shield']);_la=nz(T['haL']-T['laL']);c=(T['laL']+T['haL'])/2+nr*max(.55,float((T['haL']-(T['laL']+T['haL'])/2)@nr)+1.75*max(0,float(_la@nr))+.10);r=P.get('sr',3.5);bs=C('#8e2a1d') if kit=='mac' else C('#5b2a6b') if kit=='tyr' else BRZ
        v_,f_,k,t=disc(c,nr,r,.55);M.add(v_,f_[:,::-1],bs,.5 if kit!='alex' else .3,.1 if kit!='alex' else .9)
        a_=nz(np.cross([0,1,0],nr));b_=np.cross(nr,a_);at=lambda k,t,h=.05:c+nr*(.55*(1-k*k)+h)+r*k*(math.cos(t)*a_+math.sin(t)*b_)
        g_=np.array([[at(.86,t),at(1.03,t,.02),at(1.03,t,-.18)] for t in np.arange(40)*2*math.pi/40]);v_,f_=grid(np.vstack([g_,g_[:1]]));M.add(v_,f_,BRZ,.3,.92)
        em=C('#d9b35a') if kit!='alex' else C('#f2dfa6')
        for q in range(8):
            t=q*math.pi/4;g_=np.array([[at(k_,t-h_,.05),at(k_,t,.09),at(k_,t+h_,.05)] for k_,h_ in((.10,.62),(.3,.17),(.5,.055),(.72,.004))]);v_,f_=grid(g_);M.add(v_,f_,em,.32,.9)
        v_,f_=disc(c+nr*.58,nr,r*.15,.12,16,3)[:2];M.add(v_,f_[:,::-1],em,.3,.9)
        M.add(v_-nr*.12,f_,WOOD*.7,.8)
    if P.get('crown'):
        g_=[]
        for t in np.arange(37)*2*math.pi/36:
            d_=np.array([math.cos(t)*hr[0]*1.16,.62,math.sin(t)*hr[2]*1.14]);k_=.16+.16*(abs(math.sin(t*4))>.8);g_.append([hc+d_,hc+d_*[1.03,1,1.03]+[0,.02,0],hc+d_*[1.03,1,1.03]+[0,k_*1.6,0],hc+d_+[0,k_*1.6,0]])
        v_,f_=grid(np.array(g_));M.add(hT(v_),f_,C('#e0b040'),.25,.95);M.add(hT(v_),f_[:,::-1],C('#e0b040'),.25,.95)
    if P.get('club'):
        h=hand('R');d=nz(P['club']);v_,f_=tube(h-d*.7,h+d*4.6,.20,.62,9);M.add(v_,f_,WOOD*.8,.8)
    if P.get('hammer'):
        h=(hand('R')+hand('L'))/2;d=nz(P['hammer']);v_,f_=tube(h-d*1.6,h+d*4.4,.15,.15,7);M.add(v_,f_,WOOD,.7);q=nz(np.cross(d,[1,0,0]));v_,f_=tube(h+d*4.2-q*1.3,h+d*4.2+q*1.3,.72,.72,10);M.add(v_,f_,WOOD*.6,.8)
    if P.get('chest'):
        c=(hand('L')+hand('R'))/2+np.array([0,.55,.75]);bx=lambda w,hh,d,o,cl,ro,me:M.add(np.array([[x*w,y*hh,z*d] for x in(-1,1) for y in(-1,1) for z in(-1,1)])[[0,1,3,2, 4,6,7,5, 0,4,5,1, 2,3,7,6, 0,2,6,4, 1,5,7,3]]+c+np.array(o),[[a_,a_+1,a_+2] if q_==0 else [a_,a_+2,a_+3] for a_ in range(0,24,4) for q_ in(0,1)],cl,ro,me)
        bx(1.35,.62,.8,[0,0,0],C('#5a3418'),.7,0);bx(1.42,.10,.86,[0,.55,0],BRZ,.3,.9);bx(.12,.66,.86,[-.8,0,0],BRZ,.3,.9);bx(.12,.66,.86,[.8,0,0],BRZ,.3,.9)
        r_=np.random.default_rng(3)
        for _ in range(26):
            v_,f_=disc(c+np.array([r_.uniform(-1.15,1.15),.70+r_.uniform(0,.35),r_.uniform(-.6,.6)]),[r_.uniform(-.4,.4),1,r_.uniform(-.4,.4)],.26,.03,9,1)[:2];M.add(v_,f_,C('#ffc63a'),.34,.45)
    if P.get('bow'):
        h=hand('L');d=nz([.40,.10,1]);pp=[h+np.array([0,u*5.2,0])-d*(1-math.cos(u*1.35))*2.0 for u in np.linspace(-1,1,13)]
        for a,b in zip(pp[:-1],pp[1:]):v_,f_=tube(a,b,.15,.15,6);M.add(v_,f_,WOOD,.6)
        g_=hand('R');
        for e in(pp[0],pp[-1]):v_,f_=tube(e,g_,.03,.03,4);M.add(v_,f_,LIN,.8)
        v_,f_=tube(g_,h+d*1.6,.07,.07,5);M.add(v_,f_,WOOD,.7)
    if P.get('stone'):
        c=(hand('L')+hand('R'))/2+np.array(P['stone']);r=np.random.default_rng(8);q=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*[1.55,.95,1.05]*(1+r.uniform(-.12,.12,(8,3)));import scipy.spatial as ssx;hu=ssx.ConvexHull(q);f_=hu.simplices.copy();vv=[];ff=[]
        for t_ in f_:
            a,b,d_=q[t_]
            if np.cross(b-a,d_-a)@(a+b+d_)<0:b,d_=d_,b
            ff.append([len(vv),len(vv)+1,len(vv)+2]);vv+=[a,b,d_]
        M.add(np.array(vv)+c,ff,C('#b7a585'),.9)
    v,f,c,r,pt=M.out()
    if P.get('statue'):c=np.tile(C('#d9a441'),(len(c),1))*(.8+.2*c.mean(1,keepdims=True)/max(c.max(),1e-6));r=np.tile([.42,.55],(len(r),1))
    fl_=min(FL) if FL else v[:,1].min();fl_=min(fl_,skin(V[used],Wm[used])[:,1].min());v=v-[0,fl_-P.get('_fly',0),0];return v,f,c,r,pt
def lod(ms,n):
    """same cut for every key pose, so the poses can be blended"""
    f,c,r,pt=ms[0][1:];tot=len(f);F=len(ms);VV=[[] for _ in ms];NN=[[] for _ in ms];FF=[];CC=[];RR=[];kv=kf=k=0
    for nv,nf in pt:
        A=[m[0][kv:kv+nv] for m in ms];b=f[kf:kf+nf]-kv;cc=c[kv:kv+nv];rr=r[kv:kv+nv];kv+=nv;kf+=nf
        b=b[(b.max(1)<nv)];u=np.unique(b);mp=-np.ones(nv,int);mp[u]=np.arange(len(u));A=[a[u] for a in A];cc=cc[u];rr=rr[u];b=mp[b]
        cen=A[0][b].mean(1);key=np.c_[cc,rr];q=key[b];same=((q[:,1]==q[:,2]).all(1));fk=np.where(same[:,None],q[:,1],q[:,0]);want=max(60,int(n*nf/tot)) if n else 0
        if n and nf>220 and want<nf*.95 or (n and n<2500 and nf>60):
            want=max(24,want);a2,b2,co=fs.simplify(A[0].astype(np.float32),b.astype(np.int32),target_reduction=float(max(0,1-want/nf)),agg=4,return_collapses=True)
            if len(b2)>10:
                if F>1:
                    O_=[fs.replay_simplification(a.astype(np.float32),b.astype(np.int32),co) for a in A];b2=O_[0][1];a2=O_[0][0];assert all(len(o[0])==len(a2) and (o[1]==b2).all() for o in O_);A=[o[0].astype(float) for o in O_]
                else:A=[a2.astype(float)]
                fk=fk[cKDTree(cen).query(a2[b2].mean(1))[1]];b=b2
        uq,inv=np.unique(np.round(fk,4),axis=0,return_inverse=True);inv=inv.ravel();code=b*len(uq)+inv[:,None];uc,bi=np.unique(code,return_inverse=True);bn=bi.reshape(-1,3)
        for q_,a in enumerate(A):VV[q_].append(a[uc//len(uq)]);NN[q_].append(normals(a,b)[uc//len(uq)])
        CC.append(uq[uc%len(uq)][:,:3]);RR.append(uq[uc%len(uq)][:,3:]);FF.append(bn+k);k+=len(uc)
    return [np.vstack(x) for x in VV],np.vstack(FF),np.vstack(CC),np.vstack(RR),[np.vstack(x) for x in NN]
def _cyc(K,p):
    """smooth closed curve through (phase, degrees)"""
    from scipy.interpolate import PchipInterpolator
    x=[a for a,_ in K];y=[b for _,b in K];return float(PchipInterpolator(x,y)(p%1))*math.pi/180
GW=dict(h=[(0,27),(.12,22),(.30,5),(.50,-14),(.62,-6),(.75,21),(.87,31),(1,27)],k=[(0,5),(.12,17),(.30,8),(.45,7),(.60,38),(.72,60),(.86,30),(1,5)],f=[(0,-18),(.08,0),(.36,0),(.50,20),(.62,56),(.75,30),(.88,-4),(1,-18)])
GR_=dict(h=[(0,30),(.12,20),(.33,-20),(.45,-14),(.62,22),(.80,50),(.92,40),(1,30)],k=[(0,16),(.14,36),(.33,16),(.48,72),(.63,104),(.80,72),(.92,26),(1,16)],f=[(0,-6),(.10,0),(.20,6),(.33,46),(.48,84),(.63,70),(.80,18),(.92,-8),(1,-6)])
def walk(p,stride=.62,run=False,**k):
    """real gait curves (hip, knee, foot pitch), p = phase 0..1, 0 = left heel strikes"""
    o={};Gt=GR_ if run else GW;a=stride/(.70 if run else .62)
    for s,q in(('L',p),('R',(p+.5)%1)):
        h=_cyc(Gt['h'],q)*a;kn=_cyc(Gt['k'],q)*(.35+.65*a);fo=_cyc(Gt['f'],q)*(.35+.65*a);sx=.055 if s=='L' else -.055
        o['ul'+s]=[sx,-math.cos(h),math.sin(h)];o['ll'+s]=[sx*.2,-math.cos(h-kn),math.sin(h-kn)];o['fo'+s]=fo
    if run:q=(p%.5-.33)/.17;o['_fly']=.42*math.sin(math.pi*q) if 0<q<1 else 0
    return o
RUN_A,MAR_A,AXW_A,CAR_A=.50,.70,.60,.58
CARRY=[.30,-.25,1.0]
def poses():
    o={}
    for i in range(12):
        p=i/12;sw=math.cos(2*math.pi*p);w=walk(p,MAR_A);b=dict(off=[0,0,0],tw=-.07*sw,hip=.06*sw,seed=2*math.pi*p,hair=i*0)
        o[f'march{i}']=dict(w,**b,uaL=[.42,-.88,.18],laL=[-.05,-.10,1],shield=[.93,.06,.36],uaR=[-.30,-.90,.16+.05*sw],laR=[-.12,.18,1],spear=[0,1,.05],lean=.04,crest=0)
        o[f'alexw{i}']=dict(walk(p,AXW_A),**b,kit='alex',beard=False,crest=2,cloak=.7,clen=10,uaL=[.42,-.9,-.05+.28*sw],laL=[.02,-.75,.55+.2*sw],uaR=[-.42,-.9,-.05-.28*sw],laR=[-.02,-.75,.55-.2*sw])
        o[f'carry{i}']=dict(walk(p,CAR_A),**b,kit='worker',uaL=[.28,-.80,.55],laL=[-.42,.12,1],uaR=[-.28,-.80,.55],laR=[.42,.12,1],stone=[0,.72,-.35],lean=-.10,cuL=.35,cuR=.35,thL=[1,.2,0],thR=[-1,.2,0],nod=.12)
        o[f'run{i}']=dict(walk(p,RUN_A,run=True),off=[0,0,0],seed=2*math.pi*p,uaL=[.45,-.75,.45],laL=[-.05,.12,1],shield=[.55,.05,.85],uaR=[-.45,-.65,-.1+.3*sw],laR=[-.15,.55,1],sword=[.05,.85,.55],lean=.20,tw=-.12*sw,crest=1,cloak=1.1,clen=7.6)
    st=dict(ulL=[.13,-1,.06],llL=[.03,-1,-.03],ulR=[-.15,-1,-.05],llR=[-.05,-1,-.07])
    o['guard0']=dict(st,uaL=[.40,-.9,.2],laL=[0,-.12,1],shield=[.90,.05,.42],uaR=[-.5,-.8,.35],laR=[-.25,.35,1],spear=[0,1,.02],crest=0,cloak=.12,seed=1)
    o['tyr0']=dict(st,kit='tyr',uaL=[.75,-.65,-.1],laL=[-.75,-.55,.45],uaR=[-.55,.45,.75],laR=[-.10,.35,1],cuR=.25,look=-.1,lean=-.10,seed=2)      # pointing and mocking
    o['tyr1']=dict(st,kit='tyr',uaL=[.6,.75,.2],laL=[.15,1,.1],uaR=[-.6,.75,.2],laR=[-.15,1,.1],cuL=.3,cuR=.3,lean=-.14,seed=3)                    # both arms up
    o['tyr2']=dict(st,kit='tyr',uaL=[.40,-.9,.2],laL=[0,-.12,1],shield=[.6,.05,.8],uaR=[-.55,-.1,-.45],laR=[-.2,1,.1],spear=[0,.15,1],slen=14,sdn=6,lean=.06,seed=4)  # ready to throw
    o['tyr3']=dict(st,kit='tyr',uaL=[.8,-.6,.1],laL=[-.7,-.65,.35],uaR=[-.8,-.6,.1],laR=[.7,-.65,.35],lean=-.16,nod=-.12,seed=5)                    # hands on hips
    for i in range(4):
        q=i/4*2*math.pi;d=.35*math.sin(q);o[f'row{i}']=dict(hair=0,ulL=[.2,-.25,1],llL=[.05,-1,.45],ulR=[-.2,-.25,1],llR=[-.05,-1,.45],kit='worker',sk=1.6,lean=d-.05,uaL=[.25,-.45,.9-.3*math.sin(q)],laL=[0,.05+.1*math.cos(q),1],uaR=[-.25,-.45,.9-.3*math.sin(q)],laR=[0,.05+.1*math.cos(q),1],seed=1)
    o['alex']=dict(st,kit='alex',beard=False,uaL=[.42,-.9,-.05],laL=[-.08,-.75,.62],uaR=[-.5,-.86,.0],laR=[.05,-.82,.55],crest=2,cloak=.55,look=.12,lean=-.03,seed=1.4,clen=10.2)
    o['alexp']=dict(o['alex'],uaR=[-.45,.12,1],laR=[-.10,.10,1],haR=[-.05,.05,1],cuR=.12,look=-.15,tw=-.12)
    for i in range(12):o[f'alexr{i}']=dict(o[f'run{i}'],kit='alex',beard=False,crest=2,cloak=1.4,clen=9.4,sr=2.7)
    o['herald0']=dict(st,kit='mac',helm=False,uaL=[.42,-.9,-.05],laL=[-.08,-.75,.62],uaR=[-.5,-.45,.75],laR=[-.1,.35,1],cuR=.2,cloak=.3,seed=2)
    o['fallm']=dict(ulL=[.4,-.8,.5],llL=[.2,-.8,-.6],ulR=[-.5,-.9,-.3],llR=[-.2,-.7,-.8],uaL=[.75,-.25,.45],laL=[.1,.35,1],shield=[.60,.15,.80],uaR=[-.9,.4,-.2],laR=[-.7,.8,.2],lean=-.15,crest=1,cloak=.9,clen=7.6,seed=3)
    o['fall0']=dict(ulL=[.4,-.8,.5],llL=[.2,-.8,-.6],ulR=[-.5,-.9,-.3],llR=[-.2,-.7,-.8],helm=False,uaL=[.9,.5,.2],laL=[.6,.9,.3],uaR=[-.9,.4,-.2],laR=[-.7,.8,.2],cloak=.6,seed=3)
    rb=dict(kit='worker',sk=8.0,fullb=True)
    for i in range(8):
        p=i/8;q=2*math.pi*p;sw=math.sin(q);k=.5-.5*math.cos(q);w=walk(p,.40)
        # swim: arms reach ahead, sweep to the sides, come back; legs kick
        o[f'dive{i}']=dict(kit='worker',bare=True,barefoot=True,sk=1.9,clothc='#6a5238',seed=q,hair=0,ulL=[.16,-1,.30*math.sin(2*q)],llL=[.05,-1,.30*math.sin(2*q-1)-.22],ulR=[-.16,-1,-.30*math.sin(2*q)],llR=[-.05,-1,-.30*math.sin(2*q-1)-.22],foL=1.0,foR=1.0,uaL=[.25+.95*k,1-1.15*k,.35*k+.12],laL=[-.05+.75*k,1-1.2*k,.15+.35*k],uaR=[-.25-.95*k,1-1.15*k,.35*k+.12],laR=[.05-.75*k,1-1.2*k,.15+.35*k],cuL=.1,cuR=.1,nod=-.75,lean=-.08)
        o[f'persw{i}']=dict(walk(p,.42),**rb,off=[0,-.10+.10*math.cos(2*q),0],seed=q,clothc='#1f5a63',beltc='#c79a3a',hc='#17110d',uaL=[.32,-.86,.45],laL=[-.18,.05,1],uaR=[-.32,-.86,.45],laR=[.18,.05,1],cuL=.3,cuR=.3,chest=1,hair=0)
        o[f'herow{i}']=dict(walk(p,.50),kit='worker',bare=True,off=[0,-.12+.12*math.cos(2*q),0],seed=q,sk=3.4,clothc='#c9a262',cloak=.5,clen=6.8,cloakc='#b98236',hc='#3a2414',fullb=True,uaL=[.75,-.65,.05],laL=[.55,-.55,.35],uaR=[-.42,-.85,.15],laR=[-.10,.55,.85],club=[-.25,.75,-.6],cuL=.35)
    for i in range(4):
        q=i/4*2*math.pi;sn=math.sin(q);cs=math.cos(q)
        o[f'cut{i}']=dict(kit='worker',bare=True,barefoot=True,sk=1.9,clothc='#6a5238',seed=q,hair=0,ulL=[.2,-.9,.35+.12*sn],llL=[.1,-.8,-.55],ulR=[-.22,-1,-.05-.12*sn],llR=[-.1,-.8,-.6],foL=.8,foR=.8,uaL=[.30,.10,1],laL=[-.35,.25,1],uaR=[-.55,-.25+.05*sn,.75+.22*sn],laR=[.45,.12,.9],sword=[.95,.20,.25],swl=2.1,nod=.05,lean=.10)
        o[f'haul{i}']=dict(ulL=[.18,-.85,.50],llL=[.05,-1,-.05],ulR=[-.18,-.95,-.10],llR=[-.05,-.85,-.55],kit='worker',seed=q,hair=0,lean=-.22+.16*sn,plean=-.05,uaL=[.18,-.40,.95-.1*sn],laL=[-.22,-.02-.12*sn,1],uaR=[-.22,-.62,.75-.25*sn],laR=[.12,.05,1],cuL=1,cuR=1)
        o[f'burn{i}']=dict(ulL=[.25,-1,.28*sn],llL=[.05,-1,-.35],ulR=[-.25,-1,-.28*sn],llR=[-.05,-1,-.35],kit='mac',helm=False,seed=q,hair=0,uaL=[.6,.25+.45*sn,.35],laL=[-.65,.55,.25+.2*cs],uaR=[-.6,.25-.45*sn,.35],laR=[.65,.55,.25-.2*cs],tw=.35*sn,lean=.18*cs-.05,nod=-.2+.2*sn,cuL=.4,cuR=.4)
    for i,(a,b,c_) in enumerate(((1.0,1.05,-.3),(.75,1.0,.0),(-.35,.35,1.0),(.35,.8,.7))):
        o[f'hamr{i}']=dict(ulL=[.24,-.95,.22],llL=[.05,-1,-.10],ulR=[-.24,-.95,-.12],llR=[-.05,-1,-.25],kit='worker',seed=1.0,hair=0,lean=(-.16,-.05,.38,.12)[i],uaL=[.22,a,.75],laL=[-.35,b*.7,.65 if i<2 else 1],uaR=[-.22,a-.1,.75],laR=[.35,b*.7-.1,.65 if i<2 else 1],hammer=[0,(.55,.9,.10,.7)[i],(-.85,-.1,1,.75)[i]])
    o['pour0']=dict(st,kit='tyr',uaL=[.35,-.55,.85],laL=[-.05,-.10,1],uaR=[-.35,-.55,.85],laR=[.05,-.10,1],lean=.24,nod=.25,cuL=.6,cuR=.6,seed=6)
    o['king0']=dict(st,**rb,clothc='#6a2380',beltc='#c79a3a',cloak=.12,clen=9.8,cloakc='#3d1450',crown=1,hc='#8b8378',uaL=[.42,-.9,.12],laL=[-.55,-.10,.8],uaR=[-.42,-.9,.12],laR=[.55,-.05,.8],seed=2)
    o['kingp']=dict(o['king0'],uaR=[-.55,.05,1],laR=[-.20,.12,1],cuR=.15)
    o['seer0']=dict(st,**rb,clothc='#d9d2c0',beltc='#8a5a2a',hc='#c9c4b8',cloak=.1,clen=9.4,cloakc='#b9b09a',uaL=[.55,-.35,.75],laL=[.05,.55,.9],uaR=[-.55,-.45,.75],laR=[-.05,.45,.9],cuL=.1,cuR=.1,seed=3)
    o['parm0']=dict(st,kit='mac',helm=False,fullb=True,hc='#9a958c',cloak=.3,clen=9.8,uaL=[.42,-.9,-.05],laL=[-.35,-.5,.75],uaR=[-.45,-.55,.7],laR=[-.05,.30,1],cuR=.15,seed=5)
    o['env0']=dict(st,**rb,clothc='#6a2f78',beltc='#c79a3a',hc='#1d1511',uaL=[.42,-.88,.15],laL=[-.35,.0,.9],uaR=[-.45,-.6,.65],laR=[-.05,.35,1],cuR=.12,cuL=.3,seed=4)
    o['persn0']=dict(st,**rb,clothc='#17505c',beltc='#c79a3a',hc='#17110d',cloak=.15,clen=9.6,cloakc='#a56a1e',crown=1,uaL=[.6,-.55,.6],laL=[.15,.10,1],uaR=[-.6,-.55,.6],laR=[-.15,.10,1],cuL=.1,cuR=.1,seed=5)
    o['perst0']=dict(o['persw0'],**st,off=[0,0,0])
    o['stat0']=dict(o['herow0'],statue=1,**dict(st),off=[0,0,0],cloak=.12,seed=1)
    o['kneel0']=dict(kit='worker',ulL=[.2,-.35,.9],llL=[.05,-1,-.05],ulR=[-.15,-1,.05],llR=[-.05,-.12,-1],foR=1.2,lean=.28,nod=.35,uaL=[.35,-.6,.7],laL=[-.45,.25,.8],uaR=[-.35,-.6,.7],laR=[.45,.25,.8],cuL=.2,cuR=.2,sk=5.6,clothc='#8d7f9c',hc='#2a1c14',seed=2)
    o['alexo']=dict(o['alex'],uaR=[-.40,-.25,1],laR=[.05,.25,1],uaL=[.40,-.25,1],laL=[-.05,.25,1],cuL=.15,cuR=.15,look=0,nod=.05)
    # comedy on the wall: laughing, a man playing a donkey, his rider, donkey ears, looking down
    for i in range(4):
        q=i/4*2*math.pi;sn=math.sin(q)
        o[f'laf{i}']=dict(st,kit='tyr',uaL=[.42,-.62,.62],laL=[-.62,.05+.1*sn,.45],uaR=[-.42,-.62,.62],laR=[.62,-.05+.1*sn,.45],lean=.26+.24*sn,nod=.10-.30*sn,cuL=.3,cuR=.3,seed=q,helm=False)
        o[f'lap{i}']=dict(st,kit='tyr',uaL=[.55,-.75,.35],laL=[-.55,-.35,.55],uaR=[-.50,.15+.05*sn,.85],laR=[-.05,.10,1],cuR=.12,lean=-.16+.14*sn,nod=-.18+.12*sn,seed=q)
    o['ears0']=dict(st,kit='tyr',helm=False,uaL=[.80,.55,.05],laL=[-.45,.85,.0],uaR=[-.80,.55,.05],laR=[.45,.85,.0],cuL=.05,cuR=.05,haL=[.05,1,.05],haR=[-.05,1,.05],lean=.10,nod=.12,seed=2)
    o['four0']=dict(kit='tyr',nohide=True,helm=False,ulL=[.12,-.98,.18],llL=[.02,-.10,-1],ulR=[-.12,-.98,.05],llR=[-.02,-.10,-1],foL=1.2,foR=1.2,plean=.9,lean=1.42,nod=.25,uaL=[.12,-1,.08],laL=[.0,-1,.05],uaR=[-.12,-1,.12],laR=[.0,-1,.02],cuL=.1,cuR=.1,seed=3,sk=2.6)
    o['ride0']=dict(kit='tyr',nohide=False,ulL=[.62,-.45,.62],llL=[.10,-1,-.25],ulR=[-.62,-.45,.62],llR=[-.10,-1,-.25],uaL=[.35,-.6,.6],laL=[-.1,-.1,1],uaR=[-.55,.75,.1],laR=[-.15,1,.15],cuL=.8,cuR=.9,lean=-.14,nod=-.10,seed=4)
    o['peek0']=dict(st,kit='tyr',uaL=[.40,-.72,.60],laL=[-.05,-.55,.8],uaR=[-.40,-.72,.60],laR=[.05,-.55,.8],lean=.52,nod=.62,cuL=.4,cuR=.4,seed=5)
    o['bab0']=dict(o['tyr2'],clothc='#24508a',fullb=True,hc='#1a120c',seed=3)
    o['babs0']=dict(st,kit='tyr',clothc='#24508a',helm=False,fullb=True,hc='#2a1e16',uaL=[.42,-.9,.05],laL=[-.05,-.95,.25],uaR=[-.42,-.9,.05],laR=[.05,-.95,.25],lean=.16,nod=.42,seed=4)
    o['arch0']=dict(st,kit='tyr',uaL=[.55,.10,1],laL=[.40,.12,1],uaR=[-.95,.05,-.1],laR=[.55,.12,.9],tw=-.25,look=.2,seed=6,bow=1)
    return o
if __name__=='__main__':
    PO=poses();blob=bytearray();idx={};sc=10.2/(H1-H0);KD={}
    for n in PO:KD.setdefault(re.sub(r'\d+$','',n) if re.sub(r'\d','',n) in('march','carry','run','row','alexr','alexw','dive','persw','herow','cut','haul','burn','hamr','laf','lap') else n,[]).append(n)
    LODS={'march':(13000,1500),'carry':(12000,1400),'run':(13000,1600),'guard':(13000,1500),'tyr':(13000,1500),'row':(9000,900),'alex':(0,),'alexp':(0,),'alexr':(20000,),'alexw':(20000,),'herald':(12000,),'fall':(6000,),'arch':(13000,1500),'dive':(15000,2500),'persw':(13000,),'herow':(18000,),'cut':(15000,),'haul':(12000,1400),'burn':(13000,1500),'hamr':(12000,),'pour':(13000,1500),'king':(18000,),'kingp':(18000,),'seer':(18000,),'parm':(18000,),'env':(14000,),'persn':(16000,),'perst':(13500,),'stat':(20000,),'kneel':(10000,1300),'alexo':(0,),'laf':(14000,1600),'lap':(14000,1600),'ears':(15000,),'four':(15000,),'ride':(15000,),'peek':(14000,),'bab':(11000,1300),'babs':(11000,1300)}
    def put(a):
        while len(blob)%4:blob.append(0)
        o=len(blob);blob.extend(a.tobytes());return o
    cv=lambda v,k:np.stack([v[:,2],v[:,1],-v[:,0]],1)*k
    for n,L in KD.items():
        ms=[build(PO[x]) for x in L]
        for li,t in enumerate(LODS[re.sub(r'\d','',n).replace('fallm','fall')]):
            V_,f,c,r,N_=lod(ms,t)
            idx[n+('' if li==0 else '_f')]=dict(n=len(V_[0]),t=len(f),k=len(L),p=put(np.stack([cv(v,sc) for v in V_]).astype(np.float32)),nr=put(np.clip(np.stack([cv(v,127) for v in N_]),-127,127).astype(np.int8)),c=put(np.clip(np.sqrt(np.clip(c,0,1))*255,0,255).astype(np.uint8)),r=put(np.clip(r*255,0,255).astype(np.uint8)),i=put(f.astype(np.uint32)))
        print(n,len(L),len(ms[0][1]),idx[n]['n'],idx[n]['t'],flush=True)
    open('people.bin','wb').write(blob);json.dump(idx,open('people.json','w'));print(len(blob)/1e6,'MB')
