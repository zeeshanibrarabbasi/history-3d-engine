"""Review, part 1: everything that can be MEASURED. Same result every time, no AI, no key.
python review/measure.py VIDEO [spec.json] [-o out_dir]
spec (all optional): cuts [s], voice "stem.wav", bed "stem.wav" (music+effects), events [{t,what}], captions [[start,end,text]], allow [{t,why}]
Writes out_dir/measure.json and picture strips of every suspicious moment for part 2 (look.py)."""
import sys,json,subprocess as S,os,argparse
import numpy as np,cv2
W,H=480,270
def ff(a):return S.run(['ffmpeg','-v','error',*a],capture_output=True).stdout
def probe(v):
    j=json.loads(S.run(['ffprobe','-v','error','-show_entries','stream=codec_type,avg_frame_rate,width,height:format=duration','-of','json',v],capture_output=True,text=True).stdout);q=[s for s in j['streams'] if s['codec_type']=='video'][0];a,b=map(int,q['avg_frame_rate'].split('/'));return a/b,q['width'],q['height'],float(j['format']['duration']),any(s['codec_type']=='audio' for s in j['streams'])
def frames(v,w,h):
    p=S.Popen(['ffmpeg','-v','error','-i',v,'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=S.PIPE);n=w*h
    while True:
        r=p.stdout.read(n)
        if len(r)<n:break
        yield np.frombuffer(r,np.uint8).reshape(h,w)
def audio(f,sr=48000):return np.frombuffer(ff(['-i',f,'-ac','2','-ar',str(sr),'-f','f32le','-']),np.float32).reshape(-1,2)
db=lambda x:20*np.log10(np.maximum(x,1e-9))
def picture(v,spec,R):
    fps,ow,oh,dur,_=probe(v);w,h=(W,H) if ow>=oh else (H,W);cap=int(h*(.77 if w>h else .64))     # captions live below this line: not part of the motion checks
    F=np.stack(list(frames(v,w,h)));n=len(F);G=F[:,:cap].astype(np.float32);d=np.r_[0,[np.abs(G[i]-G[i-1]).mean() for i in range(1,n)]]
    med=np.array([np.median(np.r_[d[max(1,i-6):i],d[i+1:i+7]]) if i else 0 for i in range(n)]);lum=G.mean((1,2));sm=np.stack([cv2.resize(cv2.GaussianBlur(x,(0,0),4),(48,27)) for x in G])
    def same(i):                                     # do the pictures just before and just after show the same scene?
        a,b=sm[max(0,i-1)].ravel(),sm[min(n-1,i)].ravel();return float(np.corrcoef(a,b)[0,1])
    plan=spec.get('cuts');cuts=[];T=lambda i:round(i/fps,2);allow=spec.get('allow',[]);ok=lambda t:any(abs(a['t']-t)<.3 for a in allow)
    for i in range(1,n):
        if d[i]<=1.7*med[i]+.5 or d[i]<2.5 or d[i]<max(d[max(1,i-2):i+3]):continue
        planned=any(abs(c-i/fps)<1.6/fps for c in plan) if plan is not None else None
        if planned or (plan is None and same(i)<.80):cuts.append(i);continue
        r=d[i]/max(med[i],.3);step=abs(lum[i]-lum[i-1])
        if r<2.0 and same(i)>.93 and plan is None:continue
        if not ok(i/fps):R('jump',T(i),f'picture jumps in one frame, {r:.1f} times the movement around it'+(f', brightness changes {step:.0f}' if step>6 else ''),('high' if plan is not None else 'medium') if r>2.3 and d[i]>4.5 else 'low',"A move or hit that happens in a single frame reads as a glitch. Spread it over 6 to 8 frames with an ease in.",'3D artist / editor')
    if plan is not None:
        for c in plan:
            if not any(abs(i/fps-c)<1.6/fps for i in cuts):R('missing_cut',round(c,2),'a planned cut is not where the plan puts it','medium','The join may have slipped: voice and picture will be out of step after it.','editor')
    E=[0]+cuts+[n];edge=lambda i,m=3:min(abs(i-e) for e in E)<m
    for i in range(4,n-3):                           # flash: light goes up at once and then dies away
        up=lum[i]-lum[i-2:i].mean()
        wide=float((sm[i]-sm[max(0,i-2)]>up*.35).mean())
        if up>7 and wide>.75 and lum[i]>=lum[i-1:i+2].max() and not any(0<abs(i-c)<=2 for c in cuts) and i not in cuts:
            j=min(n-1,i+int(.5*fps))
            if lum[i]-lum[i+1:j].min()>.6*up and not ok(i/fps):R('flash',T(i),f'white flash, {up:.0f} of 255 brighter in two frames','high' if plan is not None else 'medium','A flash on top of an action hides it and looks like an error.','editor')
    run=0
    for i in range(1,n+1):                           # frozen or doubled frames where things were moving
        if i<n and d[i]<.03:run+=1;continue
        if run and i-run>2 and not ok((i-run)/fps):
            a=i-run;mv=np.median(np.r_[d[max(1,a-8):a],d[i:i+8]])
            if mv>.5 and run<fps*1.0:R('freeze',T(a),f'{run} repeated frame(s) while the picture is moving','high' if run>1 else 'medium','Repeated frames are felt as a stutter.','render')
        run=0
    dark=lum<6;run=0
    for i in range(n+1):
        if i<n and dark[i]:run+=1;continue
        if run and run<=fps*.5 and i-run>2 and i<n-2:R('black',T(i-run),f'{run} black frame(s)','high','A black frame between shots is a hole in the timeline.','editor')
        run=0
    sh=[]                                            # camera shake: fast left-right-left trembling that is not travel
    th,tw=cap//2,w//2;win=np.outer(np.hanning(th),np.hanning(tw)).astype(np.float32);tiles=[(y,x) for y in(0,cap-th) for x in(0,(w-tw)//2,w-tw)];dx=np.zeros((n,2));sure=np.zeros(n)
    for i in range(1,n):
        if i in cuts:continue
        m=[]
        for y,x in tiles:
            (p,q),c=cv2.phaseCorrelate(G[i-1][y:y+th,x:x+tw],G[i][y:y+th,x:x+tw],win)
            if c>.10:m.append((p,q))
        if len(m)>=4:
            m=np.array(m);c=np.median(m,0);agree=(np.abs(m-c).max(1)<.35+.35*np.abs(c).max()).sum()
            if agree>=4 and np.abs(c).sum()<w*.06:dx[i]=c;sure[i]=1
    jj=np.abs(np.diff(dx,axis=0,prepend=0)).sum(1)*sure*np.r_[0,sure[:-1]]/w*100;k=int(fps*.6);J=np.convolve(jj,np.ones(k)/k,'same');flips=(np.sign(dx[1:])*np.sign(dx[:-1])<0).any(1);fl=np.convolve(np.r_[0,flips&(np.abs(dx[1:]-dx[:-1]).sum(1)>.25)],np.ones(k)/k,'same')
    i=0
    while i<n:
        if J[i]>.16 and fl[i]>.28:
            a=i
            while i<n and J[i]>.11:i+=1
            if i-a>fps*.4 and not ok(a/fps):q=a+int(J[a:i].argmax());R('shake',T(a),f'camera trembles until {T(i)} s ({J[q]:.2f}% of the width per frame, back and forth)','high' if a<3*fps else 'medium','Fast shake is read as a fault, most of all in the first seconds. Keep shake slow, or only on a hit.','3D artist')
        i+=1
    L=np.diff(E)/fps
    c9=[x for x in cuts if x/fps<9]
    if len(c9)>=3 and not ok(c9[0]/fps):R('busy_opening',T(c9[0]),f'{len(c9)} cuts in the first 9 seconds','medium','The viewer has not understood the place yet. Hold one continuous shot, or make sure each picture is clear on its own.','storyboard')
    for i,x in enumerate(L):
        if x<.8 and 0<i<len(L)-1 and not ok(E[i]/fps):R('short_shot',T(E[i]),f'this shot lasts only {x:.2f} s','low','Too short to read, unless it is a fast montage on purpose.','storyboard')
    return dict(fps=fps,size=[ow,oh],duration=round(dur,2),frames=n,cuts=[T(c) for c in cuts])
def sound(v,spec,R,base):
    from scipy.signal import butter,sosfiltfilt,stft
    from scipy.ndimage import median_filter,uniform_filter1d
    SR=48000;o={};r=S.run(['ffmpeg','-hide_banner','-nostats','-i',v,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]
    g=lambda k:float([l for l in r.splitlines() if l.strip().startswith(k)][0].split()[1]);I,pk=g('I:'),g('Peak:');o['loudness']=I;o['peak']=pk
    if I<-17 or I>-11.5:R('loudness',0,f'overall loudness {I:.1f} LUFS (wanted -14, from -17 to -11.5)','medium','Too quiet next to other videos, or squashed.','sound')
    if pk>-.3:R('clipping',0,f'peaks reach {pk:.1f} dB','medium','It can crackle after upload. Keep peaks under -1 dB.','sound')
    st=lambda k:audio(os.path.join(base,spec[k])) if spec.get(k) else None;vo,bed=st('voice'),st('bed');x=bed if bed is not None else audio(v);band=lambda a,lo,hi:sosfiltfilt(butter(3,[lo,hi],'band',fs=SR,output='sos'),a,axis=0)
    env=lambda a,s=.25:np.sqrt(np.maximum(uniform_filter1d((a**2).mean(1),int(s*SR)),1e-12))
    f,t,Z=stft(x.mean(1),SR,nperseg=4096,noverlap=2048);A=db(np.abs(Z)*2);b=(f>1400)&(f<8500);fb=f[b];B=A[b];near=median_filter(B,(41,1));ex=B-near;full=db(env(x))[np.minimum((t*SR).astype(int),len(x)-1)]
    ab=-.9*np.abs(np.log2(fb/3200))*3                # the ear is most easily hurt around 3 kHz
    sc=np.where(ex>14,B+ab[:,None],-120);m=sc.max(0);lim=-44 if bed is not None else -33;o['sharpest_tone_db']=round(float(m.max()),1);hot=m>lim;hot=uniform_filter1d(hot.astype(float),9)>.5;i=0
    while i<len(t):
        if hot[i]:
            a=i
            while i<len(t) and hot[max(0,i-20):i+20].any():i+=1
            q=a+int(m[a:i].argmax());R('piercing',round(float(t[a]),2),f'ringing tone near {fb[sc[:,q].argmax()]:.0f} Hz until {t[min(i,len(t)-1)]:.1f} s, strongest at {t[q]:.1f} s','high' if m[q]>lim+5 else 'medium','A single thin tone hurts on headphones. Use a deeper recording, filter it, or cut the squeal out of the clip.','sound')
        i+=1
    if vo is not None and bed is not None:
        n=min(len(vo),len(bed));vb,bb=env(band(vo[:n],250,4500)),env(band(bed[:n],250,4500));talk=vb>np.percentile(vb[vb>vb.max()*.1],50)*.35;rat=db(vb)-db(bb);hop=SR//20;lo=[];o['voice_over_bed_db']=round(float(np.median(rat[talk])),1)
        caps=spec.get('lines') or [[i,i+2] for i in np.arange(0,n/SR-2,2)]
        for a,b_ in [(c[0],c[1]) for c in caps]:
            s=slice(int(a*SR),int(b_*SR));k=talk[s]
            if k.sum()<SR*.3:continue
            y=db(np.sqrt((vb[s][k]**2).mean())/np.sqrt((bb[s][k]**2).mean()))
            if y<10:lo.append((a,y))
        for a,y in lo:R('voice_buried',round(float(a),2),f'voice only {y:.0f} dB above music and effects (needs 10, aim 13)','high' if y<7 else 'medium','The voice always sits on top. Turn the bed down under this line.','sound')
    if spec.get('events'):
        fl=np.maximum(np.diff(db(env(x,.03))[::240],prepend=-90),0);e=np.maximum(db(env(x,.03))[::240],-58)
        for ev in spec['events']:
            a=int((ev['t']-.35)*200);q=e[max(0,a):a+150];rise=np.array([q[j]-q[max(0,j-10):j+1].min() for j in range(len(q))])+np.maximum(q-q.max(),-12)*.5;base_=np.median(e[max(0,a-300):a+300])
            if not len(q):continue
            p=(max(0,a)+int(rise.argmax()))/200-ev['t']
            if q.max()<base_+2.5:R('silent_action',ev['t'],f"no clear sound for: {ev['what']}",'medium','When something happens on screen it must be heard, softly.','sound')
            elif abs(p)>.14:R('late_sound',ev['t'],f"sound peaks {abs(p)*1000:.0f} ms {'after' if p>0 else 'before'}: {ev['what']}",'high' if p>.2 else 'medium','The peak belongs exactly on the action, with the build-up before it.','sound')
    full=audio(v);tail=db(np.sqrt((full[-int(.05*SR):]**2).mean()));
    if tail>-32:R('hard_end',round(len(full)/SR,2),f'sound is still at {tail:.0f} dB on the last frame','low','The end is chopped. Fade the last half second, unless it loops.','sound')
    return o
def captions(C,R):
    for a,b,x in C:
        w=x.split();dt=b-a
        if len(w)==1 and len(C)>1 and len(w[0])<5:R('lone_word',round(a,2),f'caption "{x}" stands alone','low','A short word alone looks like a mistake. Join it to its phrase.','editor')
        if len(x)/max(dt,.05)>24:R('fast_caption',round(a,2),f'"{x}" is on screen for {dt:.2f} s ({len(x)/dt:.0f} letters a second)','medium','Nobody can read this in time.','editor')
def strip(v,t,out,fps,n=8):                          # consecutive frames around a moment, for the eye
    a=max(0,t-3/fps);ff(['-y','-ss',f'{a:.3f}','-i',v,'-frames:v','1','-vf',f'scale=480:-2,tile=4x{n//4}','-q:v','3',out])
def main():
    ap=argparse.ArgumentParser();ap.add_argument('video');ap.add_argument('spec',nargs='?');ap.add_argument('-o',default='review_out');z=ap.parse_args();os.makedirs(z.o,exist_ok=True);spec=json.load(open(z.spec)) if z.spec else {};F=[]
    R=lambda k,t,m,s,why,role:F.append(dict(check=k,t=float(t),found=m,severity=s,why_and_fix=why,role=role))
    info=picture(z.video,spec,R)
    if probe(z.video)[4]:info.update(sound(z.video,spec,R,os.path.dirname(os.path.abspath(z.spec or '.'))))
    if spec.get('captions'):captions(spec['captions'],R)
    F.sort(key=lambda q:({'high':0,'medium':1,'low':2}[q['severity']],q['t']))
    for i,q in enumerate([q for q in F if q['check'] in('jump','flash','freeze','black','shake','missing_cut','short_shot')][:12]):q['strip']=f'moment_{i:02d}.jpg';strip(z.video,q['t'],os.path.join(z.o,q['strip']),info['fps'])
    json.dump(dict(video=os.path.basename(z.video),info=info,findings=F),open(os.path.join(z.o,'measure.json'),'w'),indent=1)
    print(json.dumps(info))
    for q in F:print(f"{q['severity']:6} {q['t']:7.2f}s {q['check']:13} {q['found']}")
    print('RESULT:','send back' if any(q['severity']=='high' for q in F) else 'look at the notes' if F else 'clean')
if __name__=='__main__':main()
