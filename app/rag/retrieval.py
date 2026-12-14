import json,re,hashlib,threading,math,collections,os
from app.config import DATA,STORAGE,EMBEDDINGS,EMBED_MODEL
CATALOG=json.loads((DATA/'catalog.json').read_text(encoding='utf-8')); DOCS={d['id']:d for d in CATALOG}
CHUNKS=json.loads((DATA/'chunks.json').read_text(encoding='utf-8')); BYID={x['id']:x for x in CHUNKS}
STOP=set('what is are the of in a an for to does how do can i me my you your on and it about with from please which where when should be tell'.split())
def tokens(s):return [x for x in re.findall(r'[a-z0-9]+',s.lower()) if x not in STOP and len(x)>1]
TOK=[collections.Counter(tokens(x['text'])) for x in CHUNKS]; DF=collections.Counter(t for c in TOK for t in c); N=len(TOK)
_lock=threading.Lock(); _store=None; _encoder=None

def embed(texts):
 global _encoder
 if EMBEDDINGS=='openai':
  import httpx
  key=os.getenv('OPENAI_API_KEY');
  if not key:raise RuntimeError('Missing OPENAI_API_KEY')
  r=httpx.post('https://api.openai.com/v1/embeddings',headers={'Authorization':'Bearer '+key},json={'model':EMBED_MODEL,'input':texts},timeout=90);r.raise_for_status();return [x['embedding'] for x in sorted(r.json()['data'],key=lambda x:x['index'])]
 if _encoder is None:
  from sentence_transformers import SentenceTransformer
  _encoder=SentenceTransformer(EMBED_MODEL)
 return _encoder.encode(texts,normalize_embeddings=True,show_progress_bar=False).tolist()
def store():
 global _store
 with _lock:
  if _store is not None:return _store
  import chromadb
  digest=hashlib.sha256((DATA/'chunks.json').read_bytes()+f'{EMBEDDINGS}:{EMBED_MODEL}'.encode()).hexdigest()
  client=chromadb.PersistentClient(path=str(STORAGE/'chroma_db')); c=client.get_or_create_collection('health_'+digest[:24],metadata={'hnsw:space':'cosine'})
  if c.count()!=len(CHUNKS):
   for i in range(0,len(CHUNKS),64):
    batch=CHUNKS[i:i+64];c.upsert(ids=[x['id'] for x in batch],documents=[x['text'] for x in batch],embeddings=embed([x['text'] for x in batch]),metadatas=[{'doc':x['doc'],'page':x['page'],'category':x['category']} for x in batch])
  _store=c;return c

def lexical(q,doc='',k=8):
 terms=set(tokens(q)); scores=[]
 for i,x in enumerate(CHUNKS):
  if doc and x['doc']!=doc:continue
  c=TOK[i]; score=sum(math.log(1+N/(1+DF[t]))*(c[t]/(1+c[t])) for t in terms if c[t]);
  if score:scores.append((score,i))
 return [dict(CHUNKS[i],score=round(s,3),method='keyword fallback') for s,i in sorted(scores,reverse=True)[:k]]
def search(q,doc='',k=5):
 if EMBEDDINGS=='offline':return lexical(q,doc,k),'keyword fallback'
 try:
  c=store(); args={'query_embeddings':embed([q]),'n_results':k,'include':['distances']}
  if doc:args['where']={'doc':doc}
  r=c.query(**args);return [dict(BYID[i],score=round(1-d,4),method='semantic cosine') for i,d in zip(r['ids'][0],r['distances'][0])],'semantic cosine'
 except Exception as e:
  print('Vector retrieval unavailable:',type(e).__name__,flush=True);return lexical(q,doc,k),'keyword fallback'
def evidence(x):
 d=DOCS[x['doc']];return {'doc':x['doc'],'title':d['title'],'publisher':d['publisher'],'year':d['year'],'page':x['page'],'excerpt':x['text'][:650],'score':x['score'],'method':x['method']}
