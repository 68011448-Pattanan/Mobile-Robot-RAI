import asyncio, json, time, os, csv, io, re
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from .core import validate_path, optimize, checksum
from .maze import import_maze, analysis
from .workshop import create_router

ROOT=Path(os.getenv('DATA_DIR',str(Path(__file__).resolve().parents[2])))
for d in ('mazes','recordings'): (ROOT/d).mkdir(parents=True,exist_ok=True)

def safe_id(v):
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,100}',v): raise HTTPException(400,'Invalid file identifier')
    return v

app=FastAPI(title='Maze Robot Workshop API')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:3004','http://127.0.0.1:3004','http://localhost:3000','http://127.0.0.1:3000'],allow_methods=['*'],allow_headers=['*'])
@app.get('/health')
async def health(): return {'ok':True}
class PathBody(BaseModel): text:str
@app.post('/path/optimize')
async def path_opt(b:PathBody):
    try: p=validate_path(b.text); short,steps=optimize(p); return dict(raw=p,optimized=short,steps=steps,checksum=checksum(short))
    except ValueError as e: raise HTTPException(400,str(e))
@app.post('/maze/import')
async def maze_import(file:UploadFile=File(...),options:str=Form('{}')):
    data=await file.read(16*1024*1024+1)
    if len(data)>16*1024*1024: raise HTTPException(413,'Maximum file size: 16 MB')
    try: return await asyncio.to_thread(import_maze,data,file.filename,json.loads(options))
    except Exception as e: raise HTTPException(400,str(e))
@app.post('/maze/analysis')
async def maze_analysis(m:dict):
    try: return analysis(m)
    except Exception as e: raise HTTPException(400,str(e))
@app.post('/mazes')
async def save_maze(m:dict):
    ident=safe_id(m['id']); (ROOT/'mazes'/f'{ident}.json').write_text(json.dumps(m)); return {'saved':ident}
@app.get('/mazes')
async def mazes():
    result=[]
    for p in (ROOT/'mazes').glob('*.json'):
        try: result.append(json.loads(p.read_text()))
        except Exception: pass
    return result
@app.get('/source/{version}')
async def source(version:str):
    paths={'v4':'workshop_robot/workshop_robot.ino'}
    if version not in paths: raise HTTPException(404)
    return PlainTextResponse((Path(os.getenv('FIRMWARE_DIR',str(Path(__file__).resolve().parents[2]/'firmware')))/paths[version]).read_text(encoding='utf-8'))
@app.post('/recordings')
async def rec_save(data:dict):
    ident=time.strftime('sim_%Y%m%d_%H%M%S'); (ROOT/'recordings'/f'{ident}.json').write_text(json.dumps(data.get('frames',[]))); return {'id':ident}
@app.get('/recordings')
async def recordings(): return [p.stem for p in sorted((ROOT/'recordings').glob('*.json'),reverse=True)]
@app.get('/recordings/{ident}')
async def rec_get(ident:str,format:str='json'):
    p=ROOT/'recordings'/f'{safe_id(ident)}.json'
    if not p.exists(): raise HTTPException(404)
    frames=json.loads(p.read_text())
    if format=='csv':
        output=io.StringIO(); keys=['timestamp','mode']+[f'sensor_{i}' for i in range(5)]+['position','error','kp','ki','kd','correction','leftMotor','rightMotor','pathIndex','lastIntersection','command']; writer=csv.DictWriter(output,keys); writer.writeheader()
        for f in frames:
            data=f['data']; s=data.get('state',{}); row={k:s.get(k,'') for k in keys}; row['timestamp']=f['timestamp']
            for i,v in enumerate(s.get('sensors',[])): row[f'sensor_{i}']=v
            if data.get('type')=='log': row['command']=data['entry']['line']
            writer.writerow(row)
        return PlainTextResponse(output.getvalue(),media_type='text/csv')
    return frames
app.include_router(create_router())
