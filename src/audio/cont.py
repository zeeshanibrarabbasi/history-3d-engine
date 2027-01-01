import soundfile as sf,numpy as np
SR=48000
b,_=sf.read('/home/claude/vk/bed4.wav');h=int(.1*SR);n=len(b)//h;r=np.array([np.sqrt((b[i*h:(i+1)*h]**2).mean()) for i in range(n)])
s=np.array([np.sqrt((r[max(0,i-6):i+6]**2).mean()) for i in range(n)]);d=20*np.log10(s+1e-6);m=np.median(d);last=-9
for i in range(10,n-45):
    j=d[i+10]-d[i]
    if (abs(j)>8.5 or d[i]<m-10) and i/10-last>1.5:print(i/10,'step',round(j,1),'level',round(d[i]-m,1));last=i/10
