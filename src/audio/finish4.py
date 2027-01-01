import numpy as np,soundfile as sf,subprocess,json
SR=48000;m,_=sf.read('mixed4a.wav');a,_=sf.read('amb3.wav');v,_=sf.read('voice3.wav');n=min(len(m),len(a));m=m[:n];a=a[:n]
if v.ndim>1:v=v[:,0]
k=int(.2*SR);e=np.sqrt(np.convolve(v[:n]**2,np.ones(k)/k,'same'));d=np.clip(e/(np.percentile(e,80)+1e-9),0,1)
x=m+a*(10**(-18.5/20))*(1-.45*d)[:,None];sf.write('t4.wav',x,SR,subtype='FLOAT')
r=subprocess.run('ffmpeg -hide_banner -nostats -i t4.wav -af loudnorm=I=-14:TP=-1.5:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr;g=-14-float(json.loads(r[r.rindex('{'):])['input_i'])
subprocess.run(f"ffmpeg -y -v error -i t4.wav -af 'volume={g}dB,aresample=192000,alimiter=limit=.82:attack=3:release=60:level=0,aresample=48000' mixed4.wav",shell=True,check=True)
print(subprocess.run("ffmpeg -hide_banner -nostats -i mixed4.wav -af ebur128=peak=true -f null - 2>&1 | tail -14",shell=True,capture_output=True,text=True).stdout)
x,_=sf.read('mixed4.wav');w=SR*3
print(' '.join(f"{i//SR}:{20*np.log10(np.sqrt((x[i:i+w]**2).mean())+1e-6):.0f}" for i in range(0,len(x)-w+1,w)))
