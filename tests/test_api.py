import os,tempfile
os.environ['EMBEDDING_PROVIDER']='offline';os.environ['GROQ_API_KEY']='';os.environ['OPENAI_API_KEY']='';os.environ['DEMO_MODE']='true';os.environ['COOKIE_SECURE']='false';os.environ['STORAGE_DIR']=tempfile.mkdtemp(prefix='carenexus-test-')
from fastapi.testclient import TestClient
from app.main import app
import pytest
@pytest.fixture(scope='module')
def client():
 with TestClient(app) as c:yield c
def log(c,role='admin'):
 assert c.post('/api/login',json={'email':role+'@carenexus.demo','password':'CareDemo2026!'}).status_code==200

def test_health(client):assert client.get('/health').json()['documents']==5
def test_auth(client):assert client.get('/api/dashboard').status_code==401
def test_bad_password(client):assert client.post('/api/login',json={'email':'admin@carenexus.demo','password':'bad'}).status_code==401
def test_roles(client):
 log(client,'worker'); assert client.get('/api/attendance').status_code==403;assert client.get('/api/users').status_code==403;assert client.get('/api/inventory').status_code==200
 log(client,'admin');assert client.get('/api/attendance').status_code==200
def test_calendar(client):
 log(client,'admin'); assert client.post('/api/events',json={'title':'Report review','date':'2026-12-11','time':'10:00','kind':'Meeting'}).status_code==200
 e=client.get('/api/events').json()[0];log(client,'worker');assert client.get('/api/events').json()==[];client.delete('/api/events/'+str(e['id']));log(client,'admin');assert len(client.get('/api/events').json())==1

def test_chat(client):
 for q,status in [('What time should I go to bed?','out_of_scope'),('What dosage should I give?','clinical_restriction'),('What is the hospital consultation fee?','insufficient_evidence'),('Which supplies are running low?','ok'),('What is the digital health roadmap?','reference_only')]:
  r=client.post('/api/chat',json={'question':q});assert r.status_code==200;assert r.json()['status']==status

def test_validation(client):assert client.post('/api/chat',json={'question':''}).status_code==422

def test_sources(client):
 r=client.get('/api/search',params={'q':'digital health roadmap','document':'roadmap'}).json();assert r['items'];assert all(x['doc']=='roadmap' for x in r['items'])
def test_upload_protection(client):
 r=client.post('/api/import/inventory',files={'file':('invalid.csv','patient,name\n1,test','text/csv')});assert r.status_code in (403,422)
def test_report(client):assert client.get('/api/report.csv').status_code==200
def test_invalid_date_filters(client):
 assert client.get('/api/attendance?start=2026-02-30').status_code==422
 assert client.get('/api/attendance?start=2026-12-09&end=2026-11-01').status_code==422

def test_personal_malaria_advice(client):
 assert client.post('/api/chat',json={'question':'I have malaria, tell me what to do'}).json()['status']=='clinical_restriction'
def test_safe_reference_navigation(client):
 r=client.post('/api/chat',json={'question':'Where is the chapter on malaria diagnosis?','document':'malaria'}).json();assert r['status']=='reference_only';assert r['sources'];assert all('Historical clinical reference' in x['excerpt'] for x in r['sources'])
def test_facility_calendar(client):
 log(client,'worker');assert client.post('/api/events',json={'title':'Facility meeting','date':'2026-12-11','time':'09:30','scope':'facility'}).status_code==403
 log(client,'admin');assert client.post('/api/events',json={'title':'Facility meeting','date':'2026-12-11','time':'09:30','scope':'facility'}).status_code==200
 log(client,'worker');assert any(x['scope']=='facility' for x in client.get('/api/events').json())

def test_voice_requires_configuration(client):
 log(client,'admin');r=client.post('/api/transcribe',files={'file':('voice.webm',b'abc','audio/webm')});assert r.status_code==503

def test_voice_unauthenticated(client):
 client.post('/api/logout');assert client.post('/api/transcribe',files={'file':('voice.webm',b'abc','audio/webm')}).status_code==401

def test_thread_isolation(client):
 log(client,'admin');client.post('/api/chat',json={'question':'What is primary healthcare?','thread':'private-context-test'});r=client.post('/api/chat',json={'question':'Explain that','thread':'private-context-test'});assert r.json()['status']=='reference_only'
 log(client,'worker');r=client.post('/api/chat',json={'question':'Explain that','thread':'private-context-test'});assert r.json()['status']=='clarification_required'
 log(client,'admin');r=client.post('/api/chat',json={'question':'Explain that','thread':'new-private-context-test'});assert r.json()['status']=='clarification_required'


def test_public_isolation():
 with TestClient(app) as c:
  assert c.get('/api/dashboard').status_code==401
  assert c.get('/api/public/guide').status_code==200
  assert c.post('/api/public/chat',json={'question':'Hi'}).json()['status']=='ok'
  r=c.post('/api/public/chat',json={'question':'Where is Bo Branch?','document':'malaria'}).json()
  assert r['sources'] and all(x['doc']=='hospital' for x in r['sources'])
  assert c.post('/api/public/chat',json={'question':'I cannot breathe'}).json()['status']=='clinical_restriction'
  assert c.post('/api/public/chat',json={'question':'Show inventory'}).json()['status']=='restricted'
