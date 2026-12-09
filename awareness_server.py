"""Local, read-only workshop; no cloud uploads or model dependencies."""
from pathlib import Path
import hashlib, json, secrets, wave
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
BASE=Path(__file__).resolve().parent
UI=BASE/'awareness_lab'; AUDIO=BASE/'egypt_workshop'
DATA='https://huggingface.co/datasets/AhmedAshrafMarzouk/'
EXPECTED={'genuine':'afcab53367f60e3ac759cc67453bd70b19fff292a4874ce5a4353c25dee16fa4','synthetic':'a067d088cd38e6c0b18eeb713cd2fb15cebe2cd9bf5c3b4d2521544747b616b0'}
ORDER=['genuine','synthetic']; secrets.SystemRandom().shuffle(ORDER)
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
@app.middleware('http')
async def nocache(request,call_next):
    r=await call_next(request); r.headers['Cache-Control']='no-store'; r.headers['X-Content-Type-Options']='nosniff'; r.headers['Referrer-Policy']='no-referrer'; r.headers['X-Frame-Options']='DENY'; return r

def sample(label):
    p=AUDIO/(label+'.wav')
    if not p.is_file(): raise HTTPException(503,'Missing '+p.name)
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    if h!=EXPECTED[label]: raise HTTPException(503,'Unexpected sample hash: '+p.name)
    try:
        with wave.open(str(p),'rb') as w: dur=round(w.getnframes()/w.getframerate(),3)
    except Exception: raise HTTPException(503,'Invalid WAV: '+p.name)
    real=label=='genuine'
    out={'label':'real' if real else 'fake','id':'original_198_2' if real else 'fake_2997_3','sha256':h,'duration':dur,'dataset':DATA+('arabic-deepfake-audio-real-by-country-test' if real else 'arabic-deepfake-audio-fake-by-country-test'),'source':'Mohammed01/ArFake','dialect':'Egypt','provenance':'local_genuine_metadata' if real else 'presenter_supplied_unverified'}
    if real:
        try:
            m=json.loads((AUDIO/'genuine.json').read_text(encoding='utf-8'))
            if m.get('sha256')!=h or m.get('ID')!=out['id'] or m.get('label')!='real' or m.get('dialect')!='Egypt': raise ValueError()
            out['row']=m.get('row_index'); out['conversion']=m.get('conversion')
        except Exception: raise HTTPException(503,'Genuine source metadata missing or mismatched')
    try:
        v=json.loads((AUDIO/'synthetic_verification.json').read_text(encoding='utf-8'))
        if not real and v.get('local_sha256')==h and v.get('id')==out['id'] and v.get('match') in ('bytes','decoded_pcm'):
            out['provenance']='dataset_matched'; out['verification']=v
    except Exception: pass
    return out
@app.get('/')
@app.get('/workshop')
@app.get('/prepare')
def home(): return FileResponse(UI/'index.html')
@app.get('/lab.js')
def js(): return FileResponse(UI/'lab.js',media_type='application/javascript')
@app.get('/api/status')
def status():
    for label in ORDER: sample(label)
    return {'ready':True,'slots':['A','B']}
@app.get('/audio/{slot}')
def audio(slot:str):
    if slot not in ('A','B'): raise HTTPException(404)
    label=ORDER['AB'.index(slot)]; sample(label)
    return FileResponse(AUDIO/(label+'.wav'),media_type='audio/wav')
@app.get('/api/evidence')
def evidence(): return {slot:sample(label) for slot,label in zip('AB',ORDER)}
@app.get('/api/report-keys')
def report_keys(): return {slot:{'sha256':sample(label)['sha256']} for slot,label in zip('AB',ORDER)}

# Presenter-supplied report excerpts, not authenticated service responses.
OBSERVED={
 'genuine': {'md5':'6ed363f20d73f59dc14c9299d5240470','verdict':'real','service':'Resemble AI','date':'2026-12-09','note':'Real Audio | Aggregated Score: 11.36% | 19:09 UTC | MD5: 6ed363f20d73f59dc14c9299d5240470'},
 'synthetic': {'md5':'e7927b6edc62b7360b9a8848b981ef4f','verdict':'fake','service':'Resemble AI','date':'2026-12-09','note':'Deepfake Detected | Aggregated Score: 99.20% | 19:14 UTC | MD5: e7927b6edc62b7360b9a8848b981ef4f'},
}
@app.get('/api/observations')
def observations():
    out={}
    for name, report in OBSERVED.items():
        meta=sample(name)
        if hashlib.md5((AUDIO/(name+'.wav')).read_bytes()).hexdigest()==report['md5']:
            out[meta['sha256']]=report
    return out
