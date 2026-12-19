import os,json,csv,io,datetime,uuid,re,threading,time
from pathlib import Path
from fastapi import FastAPI,Depends,HTTPException,Request,Response,UploadFile,File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse,StreamingResponse,RedirectResponse
from app.config import ROOT,DATA,STORAGE,KEY,EMBEDDINGS
from app.schemas import PublicChat,Login,Chat,ChatResponse,Event,Task,Feedback,UserCreate
from app.services import db,ai,workspace_v2
from app.tools import operations as op
from app.rag.retrieval import CATALOG,DOCS,CHUNKS,search,evidence
from app.services.guardrails import check
from app.services.intent import normalize
from contextlib import asynccontextmanager
@asynccontextmanager
async def life(app):
 db.init();workspace_v2.init_v2();yield
app=FastAPI(title='CareNexus | Health intelligence',version='2.0',lifespan=life)
@app.middleware('http')
async def security(request,call_next):
 if request.method not in ('GET','HEAD','OPTIONS') and request.headers.get('origin') and request.headers['origin'].split('://')[-1]!=request.headers.get('host'):
  from fastapi.responses import JSONResponse
  return JSONResponse({'detail':'Origin rejected'},403)
 r=await call_next(request);
 if request.url.path.startswith('/api/') or request.url.path=='/':r.headers['Cache-Control']='no-store'
 r.headers['X-Content-Type-Options']='nosniff';r.headers['Referrer-Policy']='no-referrer';r.headers['X-Frame-Options']='SAMEORIGIN';return r
from fastapi.responses import JSONResponse
@app.exception_handler(ValueError)
async def value_error(request,exc):
 return JSONResponse({'detail':'Invalid value or date range.'},status_code=422)
app.mount('/static',StaticFiles(directory=ROOT/'app/static'),name='static')
def user(req:Request):
 u=db.session(req.cookies.get('care_session'))
 if not u:raise HTTPException(401,'Please sign in')
 return u
def admin(u=Depends(user)):
 if u['role']!='admin':raise HTTPException(403,'Administrator access required')
 return u
def ops(u=Depends(user)):
 if u['role'] not in ('admin','operations'):raise HTTPException(403,'Operations access required')
 return u
@app.get('/')
def home():return FileResponse(ROOT/'app/static/index.html')
@app.get('/health')
def health():return {'status':'ok','llm_configured':bool(KEY),'embedding_provider':EMBEDDINGS,'documents':len(CATALOG),'chunks':len(CHUNKS)}
@app.get('/api/config')
def config():return {'demo':os.getenv('DEMO_MODE','true').lower()=='true','llm':bool(KEY),'embedding':EMBEDDINGS}
_attempts={};_lock=threading.Lock()
@app.post('/api/login')
def login(p:Login,req:Request,res:Response):
 ip=req.client.host if req.client else 'unknown'; now=time.time()
 with _lock:
  a=[t for t in _attempts.get(ip,[]) if now-t<60];_attempts[ip]=a
  if len(a)>=15:raise HTTPException(429,'Too many attempts. Try in a minute.')
  a.append(now)
 result=db.login(p.email,p.password)
 if not result:raise HTTPException(401,'Incorrect email or password')
 t,u=result;res.set_cookie('care_session',t,httponly=True,samesite='lax',secure=os.getenv('COOKIE_SECURE','false').lower()=='true',max_age=86400);return u
@app.post('/api/logout')
def logout(req:Request,res:Response):
 if req.cookies.get('care_session'):db.logout(req.cookies['care_session'])
 res.delete_cookie('care_session');return {'ok':True}
@app.get('/api/me')
def me(u=Depends(user)):return u
@app.get('/api/documents')
def documents(u=Depends(user)):return CATALOG
@app.get('/api/documents/{doc}/pdf')
def pdf(doc:str,u=Depends(user)):
 if doc not in DOCS:raise HTTPException(404,'Not found')
 if os.getenv('ENABLE_PDF_VIEW','true').lower()!='true':return RedirectResponse(DOCS[doc]['official_url'])
 return FileResponse(DATA/'documents'/f'{doc}.pdf',media_type='application/pdf')
@app.get('/api/search')
def lookup(q:str,document:str='',u=Depends(user)):
 if not 2<=len(q)<=300 or document and document not in DOCS:raise HTTPException(422,'Invalid search')
 q=normalize(q)
 b=check(q)
 if b:return {'items':[],'method':b[0],'message':b[1]}
 hits,m=search(q,document,6); out=[evidence(x) for x in hits]
 for x in out:
  if x['doc'] in ('children','malaria'):x['excerpt']='Historical clinical reference; page locator only.'
 return {'items':out,'method':m}
@app.post('/api/chat',response_model=ChatResponse)
def chat(p:Chat,u=Depends(user)):
 if KEY:
  now=time.time(); k='chat:'+str(u['id'])
  with _lock:
   a=[t for t in _attempts.get(k,[]) if now-t<3600];_attempts[k]=a
   if len(a)>=int(os.getenv('CHAT_HOURLY_LIMIT','30')):raise HTTPException(429,'Hourly AI usage limit reached.')
   a.append(now)
 if p.document and p.document not in DOCS:raise HTTPException(422,'Unknown source')
 with db.db() as c:
  prior=c.execute('SELECT question,response FROM chats WHERE user_id=? AND thread=? ORDER BY id DESC LIMIT 4',(u['id'],p.thread)).fetchall()
 history=[]
 for row in reversed(prior):
  saved=json.loads(row['response'])
  if saved.get('status') in ('ok','reference_only'):
   history.append({'question':row['question'][:1500],'answer':saved.get('answer','')[:1800]})
 r=workspace_v2.publication_answer(p.question,public=False) if not p.document and not check(p.question,scope=False) else None
 if r is None:r=ai.answer(p.question,p.document,u,history)
 # Don't store rejected requests that could contain private health information.
 if r['status'] not in ('blocked','clinical_restriction','out_of_scope'):
  with db.db() as c:
   cur=c.execute('INSERT INTO chats(user_id,thread,question,response,created) VALUES(?,?,?,?,?)',(u['id'],p.thread,p.question,json.dumps(r),datetime.datetime.now().isoformat()));r['id']=cur.lastrowid
 return r
@app.get('/api/history')
def history(u=Depends(user)):
 with db.db() as c:return [dict(x,response=json.loads(x['response'])) for x in c.execute('SELECT * FROM chats WHERE user_id=? ORDER BY id DESC LIMIT 100',(u['id'],))]
@app.post('/api/history/{id}/save')
def save(id:int,u=Depends(user)):
 with db.db() as c:c.execute('UPDATE chats SET saved=1-saved WHERE id=? AND user_id=?',(id,u['id']))
 return {'ok':True}
@app.get('/api/dashboard')
def dashboard(start:str='',end:str='',u=Depends(user)):
 d={'inventory':op.check_stock_threshold(),'schedules':op.find_service_schedule(),'documents':len(CATALOG),'source':'Synthetic facility records'}
 if u['role']!='worker':d['attendance']=op.calculate_service_volume(start,end)
 return d
@app.get('/api/inventory')
def inventory(u=Depends(user)):return op.check_stock_threshold()
@app.get('/api/services')
def services(day:str='',u=Depends(user)):return op.find_service_schedule(day)
@app.get('/api/referrals')
def referrals(u=Depends(user)):return op.get_referral_information()
@app.get('/api/attendance')
def attendance(start:str='',end:str='',department:str='',u=Depends(ops)):return op.calculate_service_volume(start,end,department)
@app.get('/api/report')
def report(start:str='',end:str='',u=Depends(ops)):return op.generate_facility_summary(start,end)
@app.get('/api/report.csv')
def reportcsv(start:str='',end:str='',u=Depends(ops)):
 d=op.calculate_service_volume(start,end);s=io.StringIO();w=csv.writer(s);w.writerow(['Synthetic facility records','Visits']);w.writerows(d['departments'].items());w.writerow(['Total',d['total']]);return Response(s.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=attendance-summary.csv'})
@app.get('/api/simulate')
def simulate(item:str,delivery:int,u=Depends(ops)):
 try:return op.simulate_delivery(item,delivery)
 except ValueError as e:raise HTTPException(422,str(e))
@app.get('/api/events')
def events(u=Depends(user)):
 with db.db() as c:return [dict(x) for x in c.execute("SELECT * FROM events WHERE user_id=? OR scope='facility' ORDER BY date,time",(u['id'],))]
@app.post('/api/events')
def event(p:Event,u=Depends(user)):
 if p.scope=='facility' and u['role'] not in ('admin','operations'):raise HTTPException(403,'Only administrators and operations staff can publish facility events')
 if re.search(r'patient|diagnos|prescri',p.title+' '+p.notes,re.I):raise HTTPException(422,'Administrative events only; no patient information')
 with db.db() as c:c.execute('INSERT INTO events(user_id,title,date,time,kind,notes,scope) VALUES(?,?,?,?,?,?,?)',(u['id'],p.title,str(p.date),p.time.strftime('%H:%M'),p.kind,p.notes,p.scope))
 return {'ok':True}
@app.delete('/api/events/{id}')
def delete_event(id:int,u=Depends(user)):
 with db.db() as c:c.execute('DELETE FROM events WHERE id=? AND user_id=?',(id,u['id']))
 return {'ok':True}
@app.get('/api/tasks')
def tasks(u=Depends(user)):
 with db.db() as c:return [dict(x) for x in c.execute('SELECT * FROM tasks WHERE user_id=?',(u['id'],))]
@app.post('/api/tasks')
def task(p:Task,u=Depends(user)):
 with db.db() as c:c.execute('INSERT INTO tasks(user_id,title) VALUES(?,?)',(u['id'],p.title))
 return {'ok':True}
@app.post('/api/tasks/{id}')
def toggle_task(id:int,u=Depends(user)):
 with db.db() as c:c.execute('UPDATE tasks SET done=1-done WHERE user_id=? AND id=?',(u['id'],id))
 return {'ok':True}
CHECKS=['Service schedules reviewed','Supply thresholds reviewed','Administrative reports complete','Digital systems reviewed','Staff training planned','Referral information reviewed','Reference dates reviewed']
@app.get('/api/readiness')
def readiness(u=Depends(user)):
 with db.db() as c:d={x['item']:bool(x['checked']) for x in c.execute('SELECT * FROM readiness WHERE user_id=?',(u['id'],))}
 return [{'item':i,'checked':d.get(i,False)} for i in CHECKS]
@app.post('/api/readiness/{idx}')
def ready(idx:int,u=Depends(ops)):
 if not 0<=idx<len(CHECKS):raise HTTPException(404,'Not found')
 with db.db() as c:c.execute('INSERT INTO readiness VALUES(?,?,1) ON CONFLICT(user_id,item) DO UPDATE SET checked=1-checked',(u['id'],CHECKS[idx]))
 return {'ok':True}
@app.get('/api/users')
def users(u=Depends(admin)):
 with db.db() as c:return [db.public(x) for x in c.execute('SELECT * FROM users')]
@app.post('/api/users')
def create_user(p:UserCreate,u=Depends(admin)):
 if os.getenv('DEMO_MODE','true').lower()=='true':raise HTTPException(403,'Staff account creation is restricted to private workspaces.')
 try:
  with db.db() as c:c.execute('INSERT INTO users(email,name,role,password) VALUES(?,?,?,?)',(p.email.lower(),p.name,p.role,db.password(p.password)))
 except Exception:raise HTTPException(409,'Account could not be created')
 return {'ok':True}
@app.post('/api/feedback')
def feedback(p:Feedback,u=Depends(user)):
 with db.db() as c:c.execute('INSERT INTO feedback(user_id,rating,comment) VALUES(?,?,?)',(u['id'],p.rating,p.comment))
 return {'ok':True}
@app.post('/api/import/{name}')
async def upload(name:str,file:UploadFile=File(...),u=Depends(ops)):
 if os.getenv('DEMO_MODE','true').lower()=='true' and os.getenv('ALLOW_DEMO_IMPORT','false').lower()!='true':raise HTTPException(403,'Imports are restricted in this shared workspace.')
 raw=await file.read(2_000_001)
 if len(raw)>2_000_000:raise HTTPException(413,'Maximum 2 MB')
 try:
  s=raw.decode('utf-8-sig'); rows=list(csv.DictReader(io.StringIO(s)));n=op.validate_rows(name,rows);p=STORAGE/(name+'.csv');tmp=p.with_suffix('.tmp');tmp.write_text(s,encoding='utf-8');tmp.replace(p)
 except Exception:raise HTTPException(422,'CSV failed validation. Use exact sample schema, unique records and valid nonnegative quantities/dates.')
 return {'rows':n,'status':'updated','label':'sample facility records'}
@app.get('/api/learning')
def learning(u=Depends(user)):return json.loads((DATA/'learning.json').read_text(encoding='utf-8'))
@app.get('/api/evaluation')
def evaluation(u=Depends(admin)):
 p=STORAGE/'evaluation.json';p=p if p.exists() else ROOT/'docs/evaluation-results.json'
 return json.loads(p.read_text()) if p.exists() else {'status':'not run','cases':[]}
@app.post('/api/evaluation')
def run_evaluation(u=Depends(admin)):
 from tests.evaluate import evaluate
 return evaluate()

@app.post('/api/transcribe')
async def transcribe(file:UploadFile=File(...),u=Depends(user)):
 """Short, explicitly submitted recordings; never persist audio on the server."""
 import httpx
 from app.config import BASE,PROVIDER
 if not KEY:raise HTTPException(503,'Configure the AI API key for recorded voice transcription. Browser dictation is still available.')
 allowed={'audio/webm':'webm','audio/ogg':'ogg','audio/mp4':'m4a','audio/wav':'wav','audio/mpeg':'mp3','audio/x-wav':'wav'}
 typ=(file.content_type or '').split(';')[0]
 if typ not in allowed:raise HTTPException(415,'Unsupported recording format.')
 raw=await file.read(10_000_001)
 if not raw or len(raw)>10_000_000:raise HTTPException(413,'Record a shorter message (maximum 10 MB).')
 now=time.time();k='voice:'+str(u['id'])
 with _lock:
  a=[t for t in _attempts.get(k,[]) if now-t<3600];_attempts[k]=a
  if len(a)>=15:raise HTTPException(429,'Hourly transcription limit reached.')
  a.append(now)
 model=os.getenv('TRANSCRIPTION_MODEL','whisper-1' if PROVIDER=='openai' else 'whisper-large-v3-turbo')
 try:
  async with httpx.AsyncClient(timeout=90) as c:
   r=await c.post(BASE+'/audio/transcriptions',headers={'Authorization':'Bearer '+KEY},files={'file':('recording.'+allowed[typ],raw,typ)},data={'model':model,'response_format':'json'});r.raise_for_status();t=str(r.json()['text']).strip()
  if not t:raise ValueError('empty')
  return {'text':t[:4000]}
 except Exception:raise HTTPException(502,'Transcription failed. Try browser dictation or type your question.')

@app.get('/api/public/guide')
def public_guide():return FileResponse(DATA/'documents/hospital.pdf',media_type='application/pdf')

@app.post('/api/public/chat',response_model=ChatResponse)
def public_chat(p:PublicChat,req:Request):
 from app.services.public import answer
 now=time.time(); k='public:'+ (req.client.host if req.client else 'unknown')
 with _lock:
  a=[t for t in _attempts.get(k,[]) if now-t<3600];_attempts[k]=a
  if len(a)>=20:raise HTTPException(429,'Hourly public AI limit reached.')
  a.append(now)
 return answer(p.question,[{"question":p.previous_question}] if p.previous_question else [])

workspace_v2.register(app,user,admin,ops)
