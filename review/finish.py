"""One film from raw picture to output: sound, captions, check, repair, check again, editor's eye, verdict.
python review/finish.py VIDEO_DIR raw.mp4 [--out out]
VIDEO_DIR holds vo.flac, bed.flac, post.py, spec.json, script.txt"""
import sys,os,json,subprocess as S,shutil
import soundfile as sf
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import sound
V,raw=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]);O=os.path.abspath(sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else 'out_final');os.makedirs(O,exist_ok=True);say=lambda k,m:print(f'::{k} title=review::'+m.replace('\n',' ')[:900] if os.environ.get('GITHUB_ACTIONS') else f'{k}: {m}',flush=True)
spec=json.load(open(V+'/spec.json'));vo,_=sf.read(V+'/vo.flac');bed,_=sf.read(V+'/bed.flac');w,h=map(int,S.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',raw],capture_output=True,text=True).stdout.strip().split(',')[:2]);sf.write(O+'/vo.wav',vo,48000)
os.chdir(V);sound.mix(vo,bed,O+'/mix.wav');S.run([sys.executable,'post.py',raw,O+'/pic.mp4',str(w),str(h),os.path.join(H,'../fonts/InterDisplay-Bold.otf'),O+'/mix.wav'],check=True);spec['captions']=json.load(open(O+'/captions.json')) if os.path.exists(O+'/captions.json') else [];repairs=[]
for turn in range(4):
    sf.write(O+'/bed.wav',bed,48000);spec.update(voice='vo.wav',bed='bed.wav');json.dump(spec,open(O+'/spec.json','w'));S.run(['ffmpeg','-v','error','-y','-i',O+'/pic.mp4','-i',O+'/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',O+'/film.mp4'],check=True)
    S.run([sys.executable,H+'/measure.py',O+'/film.mp4',O+'/spec.json','-o',O],check=True,stdout=S.DEVNULL if turn else None);R=json.load(open(O+'/measure.json'));bad=[q for q in R['findings'] if q['check'] in('piercing','voice_buried') and q['severity']!='low']
    if not bad or turn==3:break
    bed,d=sound.fix(vo,bed,bad,spec.get('lines',[]));repairs+=d;sound.mix(vo,bed,O+'/mix.wav')
S.run([sys.executable,H+'/look.py','film',O+'/film.mp4',O,V+'/script.txt'],check=True);E=json.load(open(O+'/look.json'));no={m['strip'] for m in E.get('measured',[]) if not m['real']};yes={m['strip'] for m in E.get('measured',[]) if m['real']}-{None}
left=[q for q in R['findings'] if (q['severity']=='high' or q.get('strip') in yes) and q.get('strip') not in no];faults=[q for q in E.get('faults',[]) if q['severity']=='high'];ok=not left and not faults
verdict='READY' if ok and E['seen'] else 'READY BY MEASURE, NOT YET SEEN BY THE EDITOR' if ok else 'SEND BACK';json.dump(dict(verdict=verdict,repaired=repairs,measured=R['findings'],editor=E,info=R['info']),open(O+'/report.json','w'),indent=1)
L=[f'# {verdict}','',f"Film: {R['info']['duration']} s, loudness {R['info'].get('loudness')}, voice {R['info'].get('voice_over_bed_db')} dB above music and effects",'','## Repaired by itself',*(['- '+x for x in repairs] or ['- nothing was needed']),'','## Measured',*([f"- {q['severity']}, {q['t']} s: {q['found']}. {q['why_and_fix']} ({q['role']})"+(' The editor looked: natural movement.' if q.get('strip') in no else '') for q in R['findings']] or ['- clean']),'','## Editor',E.get('in_one_line') or 'Did not look: '+E['by'],*[f"- {q['severity']}, {q['t']} s, rule {q['rule']}: {q['seen']} WHY: {q['why']} DO: {q['order']} ({q['role']})" for q in E.get('faults',[])],*['- keep: '+x for x in E.get('keep',[])]];open(O+'/REPORT.md','w').write('\n'.join(L))
if os.environ.get('GITHUB_STEP_SUMMARY'):shutil.copy(O+'/REPORT.md',os.environ['GITHUB_STEP_SUMMARY'])
say('notice',f"{verdict}. {len(repairs)} sound repairs. {json.dumps(R['info'])}")
for q in R['findings'][:6]:say('warning',f"{q['severity']} {q['t']}s {q['check']}: {q['found']}")
say('notice','Editor: '+(E.get('in_one_line') or 'did not look, '+E['by']));[say('warning',f"editor {q['severity']} {q['t']}s rule {q['rule']}: {q['seen']} DO: {q['order']}") for q in E.get('faults',[])[:6]]
for f in('vo.wav','bed.wav','pic.mp4','spec.json'):
    if os.path.exists(f'{O}/{f}'):os.remove(f'{O}/{f}')
