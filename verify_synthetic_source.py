"""Attempt an exact match to the public research row. No local audio is uploaded."""
import hashlib, io, json, urllib.request, urllib.parse
from pathlib import Path
import soundfile as sf
import numpy as np
BASE=Path(__file__).resolve().parent/'egypt_workshop'
DATASET='AhmedAshrafMarzouk/arabic-deepfake-audio-fake-by-country-test'
ID='fake_2997_3'
def get(url,limit):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoiceShield-Educational/0.9'}),timeout=30) as response:
        raw=response.read(limit+1)
    if len(raw)>limit: raise ValueError('Response too large')
    return raw

def main():
    local=(BASE/'synthetic.wav').read_bytes()
    q=urllib.parse.urlencode(dict(dataset=DATASET,config='egypt',split='test',where='"ID" = \'fake_2997_3\'',offset=0,length=10))
    entries=json.loads(get('https://datasets-server.huggingface.co/filter?'+q,4*1024*1024))['rows']
    rows=[e for e in entries if e['row'].get('ID')==ID and str(e['row'].get('label','')).lower()=='fake' and str(e['row'].get('dialect','')).lower()=='egypt']
    if len(rows)!=1: raise ValueError('Expected one independently labelled row; found '+str(len(rows)))
    entry=rows[0]; row=entry['row']; assets=row.get('audio',[]); assets=assets if isinstance(assets,list) else [assets]
    url=next(a['src'] for a in assets if isinstance(a,dict) and a.get('src'))
    u=urllib.parse.urlparse(url); host=u.hostname or ''
    if u.scheme!='https' or not (host=='huggingface.co' or host.endswith('.huggingface.co') or host.endswith('.hf.co')): raise ValueError('Unexpected audio host')
    raw=get(url,10*1024*1024)
    match='bytes' if raw==local else None
    if not match:
        x,sr=sf.read(io.BytesIO(raw),dtype='float64',always_2d=True)
        y,lr=sf.read(io.BytesIO(local),dtype='float64',always_2d=True)
        if sr==lr and x.shape==y.shape and np.array_equal(x,y): match='decoded_pcm'
    if not match: raise ValueError('Published audio differs from local file; no exact match established')
    result={'dataset':DATASET,'id':ID,'row':entry.get('row_idx'),'label':'fake','dialect':'Egypt','source':row.get('source'),'local_sha256':hashlib.sha256(local).hexdigest(),'published_sha256':hashlib.sha256(raw).hexdigest(),'match':match}
    (BASE/'synthetic_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('SOURCE MATCH:',match); print(json.dumps(result,indent=2))
if __name__=='__main__':
    try: main()
    except Exception as e: print('SOURCE NOT VERIFIED:',e); raise SystemExit(1)
