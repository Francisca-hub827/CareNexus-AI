import os
from pathlib import Path
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parents[1]
load_dotenv(ROOT/'.env')
DATA=ROOT/'data'
STORAGE=Path(os.getenv('STORAGE_DIR',str(ROOT/'storage')))
STORAGE.mkdir(parents=True,exist_ok=True)
PROVIDER=os.getenv('LLM_PROVIDER','groq').lower()
EMBEDDINGS=os.getenv('EMBEDDING_PROVIDER','local').lower()
EMBED_MODEL=os.getenv('EMBEDDING_MODEL','text-embedding-3-small' if EMBEDDINGS=='openai' else 'sentence-transformers/all-MiniLM-L6-v2')
MODEL=os.getenv('OPENAI_MODEL','gpt-4.1-mini') if PROVIDER=='openai' else os.getenv('GROQ_MODEL','openai/gpt-oss-120b')
KEY=os.getenv('OPENAI_API_KEY','') if PROVIDER=='openai' else os.getenv('GROQ_API_KEY','')
BASE='https://api.openai.com/v1' if PROVIDER=='openai' else 'https://api.groq.com/openai/v1'

if os.getenv('PREVIEW_MODE','false').lower()=='true':
 KEY=''
 EMBEDDINGS='offline'
