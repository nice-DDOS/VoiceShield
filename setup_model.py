"""One-time download; no audio is uploaded. Run only during setup."""
from huggingface_hub import hf_hub_download
from pathlib import Path
import shutil, hashlib
from core import MODEL
p=hf_hub_download(repo_id='Tamarillo/voice-deepfake-guard-base',filename='onnx/model_quantized.onnx')
MODEL.parent.mkdir(exist_ok=True)
shutil.copyfile(p,MODEL)
with MODEL.open('rb') as f: print('Local model SHA-256:',hashlib.file_digest(f,'sha256').hexdigest())
