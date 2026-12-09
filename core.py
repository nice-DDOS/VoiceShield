"""Local audio forensics. No identity inference; no fabricated detection."""
import hashlib, io, math, time
from pathlib import Path
from functools import lru_cache
import numpy as np
import soundfile as sf
from scipy import signal

MODEL = Path(__file__).parent / 'models' / 'model_quantized.onnx'
MAX_BYTES = 15 * 1024 * 1024

def read_audio(raw):
    if not raw or len(raw) > MAX_BYTES: raise ValueError('File must be 1 byte–15 MB.')
    with sf.SoundFile(io.BytesIO(raw)) as f:
        if not 8000 <= f.samplerate <= 192000 or not 1 <= f.channels <= 8 or not 0 < len(f) <= f.samplerate * 30:
            raise ValueError('Audio must be 0–30 seconds, 8–192 kHz, up to 8 channels.')
        sr, channels, fmt, subtype = f.samplerate, f.channels, f.format, f.subtype
        x = f.read(dtype='float32', always_2d=True)
    if not np.isfinite(x).all(): raise ValueError('Invalid audio samples.')
    return x.mean(axis=1), sr, {'format':fmt,'subtype':subtype,'channels':channels,'sample_rate':sr,'duration':round(len(x)/sr,3),'sha256':hashlib.sha256(raw).hexdigest()}

def features(x, sr):
    stride = max(1, math.ceil(len(x)/1200))
    # Min/max envelope preserves peaks rather than arbitrarily decimating them.
    env = [[float(np.min(x[i:i+stride])),float(np.max(x[i:i+stride]))] for i in range(0,len(x),stride)]
    n = min(512,len(x)); hop=max(1,n//4)
    f,t,z=signal.stft(x,fs=sr,nperseg=n,noverlap=n-hop)
    z=20*np.log10(np.maximum(np.abs(z),1e-6))
    ii=np.linspace(0,len(f)-1,min(96,len(f))).astype(int); jj=np.linspace(0,len(t)-1,min(200,len(t))).astype(int)
    return {'waveform':env,'spectrogram':np.round(np.clip(z[np.ix_(ii,jj)],-100,0),1).tolist(),'max_hz':sr/2,'rms_dbfs':round(20*np.log10(max(float(np.sqrt(np.mean(x*x))),1e-8)),2),'peak_dbfs':round(20*np.log10(max(float(np.max(np.abs(x))),1e-8)),2),'clipped_fraction':round(float(np.mean(np.abs(x)>=.999)),5)}

@lru_cache(maxsize=1)
def session():
    import onnxruntime as ort
    return ort.InferenceSession(str(MODEL), providers=['CPUExecutionProvider'])

def detect(x,sr):
    if not MODEL.is_file(): return {'state':'unavailable','reason':'Local model not installed.'}
    if len(x)/sr < 2 or np.sqrt(np.mean(x*x)) < .001: return {'state':'inconclusive','reason':'Audio too short or quiet; speech quality needs review.'}
    try:
        g=math.gcd(sr,16000); y=signal.resample_poly(x,16000//g,sr//g).astype(np.float32)
        # Evaluate consecutive windows; avoid a verdict without locally validated thresholds.
        windows=[]
        for start in range(0,len(y),64000):
            w=y[start:start+64000]
            if len(w)<32000: continue
            if np.sqrt(np.mean(w*w))<.001: continue
            w=(w-w.mean())/np.sqrt(w.var()+1e-7)
            logits=np.asarray(session().run(None,{'input_values':w[None,:].astype(np.float32)})[0]).reshape(-1)
            if logits.size!=2 or not np.isfinite(logits).all(): raise ValueError('Unexpected model output')
            a=logits-logits.max(); p=np.exp(a)/np.exp(a).sum()
            windows.append({'start_s':round(start/16000,2),'end_s':round((start+len(w))/16000,2),'synthetic_score':round(float(p[0]),4)})
        if not windows: return {'state':'inconclusive','reason':'No usable window.'}
        return {'state':'unvalidated','model':'Tamarillo/voice-deepfake-guard-base (ONNX)','windows':windows,'reason':'Raw model scores, not probabilities of authenticity. No locally validated decision threshold.'}
    except Exception as e:
        return {'state':'unavailable','reason':f'Inference failed ({type(e).__name__}).'}

def analyze(raw):
    start=time.perf_counter(); x,sr,meta=read_audio(raw)
    report={'metadata':meta,'signal':features(x,sr),'detection':detect(x,sr)}
    report['elapsed_s']=round(time.perf_counter()-start,3)
    return report
