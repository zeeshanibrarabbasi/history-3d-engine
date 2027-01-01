"""Review, part 3: what only an EYE can judge. Gemini gets EDITOR.md, the script, the measured faults and the film itself.
python review/look.py film VIDEO out_dir [script.txt]     after the render
python review/look.py plan script.txt [out_dir]           before anything is built: finds missing causes and dull stretches in the script
Needs GEMINI_API_KEY (free key). Without it, it says so and never pretends that the film was seen."""
import sys,os,json,base64,subprocess as S,urllib.request,urllib.error,time,tempfile
H=os.path.dirname(os.path.abspath(__file__));MODELS=('gemini-3.8-flash','gemini-3.7-flash','gemini-3.6-flash','gemini-flash-latest')
F={'type':'OBJECT','properties':{'t':{'type':'NUMBER','description':'second in the film'},'rule':{'type':'INTEGER','description':'number of the rule in the list'},'seen':{'type':'STRING','description':'what exactly is visible or audible at that second'},'why':{'type':'STRING'},'order':{'type':'STRING','description':'exact repair order'},'role':{'type':'STRING','enum':['script','storyboard','3D artist','sound','editor']},'severity':{'type':'STRING','enum':['high','medium','low']},'sure':{'type':'NUMBER','description':'0 to 1'}},'required':['t','rule','seen','why','order','role','severity','sure']}
def schema(extra):return {'type':'OBJECT','properties':{**extra,'faults':{'type':'ARRAY','items':F},'keep':{'type':'ARRAY','items':{'type':'STRING'}},'verdict':{'type':'STRING','enum':['pass','send back']},'in_one_line':{'type':'STRING'}},'required':[*extra,'faults','keep','verdict','in_one_line']}
def ask(parts,sch):
    k=os.environ.get('GEMINI_API_KEY','').strip()
    if not k:return None,'no GEMINI_API_KEY'
    body=json.dumps({'contents':[{'role':'user','parts':parts}],'generationConfig':{'temperature':.2,'responseMimeType':'application/json','responseSchema':sch}}).encode();err=''
    for m in MODELS:
        for wait in(0,20,60):
            time.sleep(wait)
            try:
                q=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent',body,{'Content-Type':'application/json','x-goog-api-key':k});j=json.load(urllib.request.urlopen(q,timeout=400));return json.loads(''.join(p.get('text','') for p in j['candidates'][0]['content']['parts'] if not p.get('thought'))),m
            except urllib.error.HTTPError as e:
                err=f'{m}: HTTP {e.code} '+e.read().decode(errors='ignore')[:160].replace(k,'***')
                if e.code not in(429,500,503):break
            except Exception as e:err=f'{m}: {type(e).__name__}'
    return None,err
b64=lambda f,m:{'inlineData':{'mimeType':m,'data':base64.b64encode(open(f,'rb').read()).decode()}}
def film(v,out,script=None):
    R=json.load(open(out+'/measure.json'));dur=R['info']['duration'];t=tempfile.mktemp('.mp4');S.run(['ffmpeg','-v','error','-y','-i',v,'-vf',"scale='if(gt(iw,ih),640,-2)':'if(gt(iw,ih),-2,640)'",'-c:v','libx264','-crf','27','-preset','fast','-c:a','aac','-b:a','64k',t],check=True)
    P=[{'text':open(H+'/EDITOR.md').read()},{'text':'The narration:\n'+(open(script).read() if script else '(not given, listen to it)')},{**b64(t,'video/mp4'),'videoMetadata':{'fps':4}}]
    m=[q for q in R['findings'] if q.get('strip')][:8]
    if m:
        P.append({'text':'A program measured these moments. Each picture shows 8 frames in a row, left to right, top to bottom. For each one decide in "measured" whether a viewer would really see a fault there, or whether it is natural movement.'})
        for q in m:P+=[{'text':f"{q['strip']}: {q['t']} s, {q['found']}"},b64(f"{out}/{q['strip']}",'image/jpeg')]
    M={'measured':{'type':'ARRAY','items':{'type':'OBJECT','properties':{'strip':{'type':'STRING'},'real':{'type':'BOOLEAN'},'reason':{'type':'STRING'}},'required':['strip','real','reason']}},'story_in_your_words':{'type':'STRING','description':'the chain of cause and effect as a stranger would understand it, step by step'}}
    P.append({'text':f'The film lasts {dur} seconds. Watch it to the end, then judge it by the ten rules.'});a,who=ask(P,schema(M));os.remove(t)
    if a:
        a['faults']=[q for q in a['faults'] if 0<=q['t']<=dur+.5 and q['sure']>=.5]
        for q in a['faults']:                       # the eye is polite; these rules are not negotiable
            if q['rule'] in(1,2,3,7) and q['severity']=='medium' and q['sure']>=.7:q['severity']='high'
        a['verdict']='send back' if any(q['severity']=='high' for q in a['faults']) else 'pass'
    json.dump({'seen':bool(a),'by':who,**(a or {})},open(out+'/look.json','w'),indent=1);return a,who
def plan(f,out='.'):
    a,who=ask([{'text':open(H+'/EDITOR.md').read()},{'text':'Nothing is built yet. This is only the script. Judge rules 1 to 5 and 10. Use t as the line number. In "storyboard" write for every line what the viewer sees while it is spoken, where the cut falls and the one sound that matters.\n\n'+open(f).read()}],schema({'storyboard':{'type':'ARRAY','items':{'type':'OBJECT','properties':{'line':{'type':'STRING'},'picture':{'type':'STRING'},'cut':{'type':'STRING'},'sound':{'type':'STRING'}},'required':['line','picture','cut','sound']}}}));json.dump({'seen':bool(a),'by':who,**(a or {})},open(out+'/plan.json','w'),indent=1);return a,who
if __name__=='__main__':
    a,who=film(*sys.argv[2:5]) if sys.argv[1]=='film' else plan(*sys.argv[2:4]);print('EDITOR:',a['verdict']+', '+a['in_one_line'] if a else 'did not look: '+who)
    for q in (a or {}).get('faults',[]):print(f"{q['severity']:6} {q['t']:6} rule {q['rule']}: {q['seen']} -> {q['order']} ({q['role']})")
