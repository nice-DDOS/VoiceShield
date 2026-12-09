from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from starlette.concurrency import run_in_threadpool
from core import analyze, MAX_BYTES, MODEL
app=FastAPI(title='VoiceShield',docs_url=None,redoc_url=None,openapi_url=None)
root=Path(__file__).parent
app.mount('/static',StaticFiles(directory=root/'static'),name='static')
@app.get('/')
def index(): return FileResponse(root/'static/index.html')
@app.get('/api/status')
def status(): return {'model_file_present':MODEL.is_file(),'local_only':True}
@app.post('/api/analyze')
async def inspect(file: UploadFile=File(...)):
    try:
        raw=await file.read(MAX_BYTES+1)
        return await run_in_threadpool(analyze,raw)
    except (ValueError,RuntimeError) as e: raise HTTPException(400,str(e))
    finally: await file.close()
