"""Review, part 2: repairs the sound faults that measure.py found. Picture faults are never patched here, they go back to the 3D artist.
fix(voice, bed, findings, lines) -> (new bed); mix(voice, bed) -> finished stereo at -14 LUFS"""
import numpy as np,subprocess as S,soundfile as sf,os,tempfile
from scipy.signal import stft,istft
from scipy.ndimage import median_filter,uniform_filter1d
SR=48000
def smooth(g,s):
    h=int(s*SR);w=np.hanning(2*h+1);from scipy.signal import fftconvolve;return fftconvolve(np.pad(g,h,mode='edge'),w/w.sum(),'valid')
def dering(x,over=9):
    o=np.zeros_like(x)
    for c in range(2):
        f,t,Z=stft(x[:,c],SR,nperseg=4096,noverlap=3072);A=20*np.log10(np.abs(Z)+1e-9);ex=np.maximum(A-(median_filter(A,(61,1))+over),0);G=-.92*ex*(A>-75)*np.clip((f-900)/500,0,1)[:,None];G=np.minimum(G,np.maximum(np.roll(G,1,0),np.roll(G,-1,0))*.8);y=istft(Z*10**(uniform_filter1d(G,3,axis=1)/20),SR,nperseg=4096,noverlap=3072)[1][:len(x)];o[:len(y),c]=y
    return o
def fix(vo,bed,findings,lines):
    bed=bed.copy();n=len(bed);done=[];g=np.zeros(n)
    if any(q['check']=='piercing' for q in findings):
        y=dering(bed);k=np.zeros(n)
        for q in findings:
            if q['check']=='piercing':
                e=float(q['found'].split('until ')[1].split(' s')[0]);k[max(0,int((q['t']-.4)*SR)):int((e+.4)*SR)]=1;done.append(f"ringing tone taken out at {q['t']} s")
        k=smooth(k,.15)[:,None];bed=bed*(1-k)+y*k
    for q in findings:
        if q['check']=='voice_buried':
            y=float(q['found'].split('only ')[1].split(' dB')[0]);ln=[l for l in lines if abs(l[0]-q['t'])<.02] or [[q['t'],q['t']+2]];a,b=ln[0][:2];g[max(0,int((a-.12)*SR)):int((b+.1)*SR)]=-(13.5-y);done.append(f"music and effects {13.5-y:.0f} dB lower under the line at {a} s")
    return bed*10**(smooth(g,.18)/20)[:,None],done
def mix(vo,bed,out):
    n=max(len(vo),len(bed));x=np.zeros((n,2));x[:len(vo)]+=vo;x[:len(bed)]+=bed;t=tempfile.mktemp('.wav');sf.write(t,x,SR,subtype='FLOAT');g=0
    for _ in range(3):
        S.run(['ffmpeg','-v','error','-y','-i',t,'-af',f'volume={g}dB,alimiter=limit=0.84:attack=5:release=90:level=0','-ar','48000',out],check=True);I=float([l for l in S.run(['ffmpeg','-hide_banner','-nostats','-i',out,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1].splitlines() if l.strip().startswith('I:')][0].split()[1])
        if abs(I+14.2)<.25:break
        g+=-14.2-I
    os.remove(t)
