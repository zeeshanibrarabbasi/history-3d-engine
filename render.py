"""python render.py VIDEO_DIR PART PARTS  ->  out/seg_PART.mp4  (this branch: Blender Cycles shots)"""
import sys, os, json, subprocess as S, shutil
V, i, n = sys.argv[1].rstrip('/'), int(sys.argv[2]), int(sys.argv[3]); C = json.load(open(V + '/cfg.json')); z = os.environ.get('SIZE', '').strip()
if z: C.update(zip(('w', 'h', 'spp'), map(int, z.split('x'))))     # quick test, e.g. 270x480x3
st = C['step']
if shutil.which('sudo'): S.run('sudo apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6 libice6 libxkbcommon0 libgomp1 libxkbcommon-x11-0', shell=True)
S.run([sys.executable, '-m', 'pip', 'install', '-q', 'uv'], check=True)
import re; SH = [(a, round((float(c) - float(b)) * 24)) for a, b, c in re.findall(r'(\w)=\(([\d.]+), ([\d.]+)\)', next(l for l in open(V + '/shots.py') if l.startswith('SH =')))]
al = [(s, f) for s, k in SH for f in range(0, k, st)]; N = len(al); me = al[N * i // n:N * (i + 1) // n]; os.makedirs('fr', exist_ok=True)
for s in dict.fromkeys(q[0] for q in me):
    fs = [f for q, f in me if q == s]
    S.run(['uv', 'run', '--no-project', '--python', '3.13', '--with', 'bpy==5.1.2', '--with', 'pillow', 'python', V + '/shots.py', s, f'r{fs[0]}-{fs[-1] + 1}-{st}', str(C['w']), str(C['h']), str(C['spp']), 'fr'], check=True)
open('l.txt', 'w').write(''.join(f"file 'fr/{s}{f:04d}.jpg'\nduration {st / 24}\n" for s, f in me))
S.run(['ffmpeg', '-y', '-loglevel', 'error', '-r', str(24 // st if 24 % st == 0 else 24), '-f', 'image2pipe', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p', '-video_track_timescale', '12288', f'out/seg_{i:03d}.mp4'], input=b''.join(open(f'fr/{s}{f:04d}.jpg', 'rb').read() for s, f in me), check=True)
