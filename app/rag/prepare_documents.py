"""Re-extract local mentor-supplied PDFs. Update catalog metadata manually when a source changes."""
import json,re
from app.config import DATA
from pypdf import PdfReader

def prepare():
 catalog=json.loads((DATA/'catalog.json').read_text(encoding='utf-8'));chunks=[]
 for d in catalog:
  pdf=PdfReader(DATA/'documents'/f"{d['id']}.pdf");d['pages']=len(pdf.pages)
  for n,p in enumerate(pdf.pages,1):
   text=re.sub(r'\s+',' ',p.extract_text() or '').strip();words=text.split()
   for k in range(0,len(words),170):
    t=' '.join(words[max(0,k-30):k+170])
    if len(t)>100:chunks.append(dict(id=f"{d['id']}-{n}-{k}",doc=d['id'],page=n,text=t,category=d['category']))
 (DATA/'chunks.json').write_text(json.dumps(chunks,ensure_ascii=False),encoding='utf-8');(DATA/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8');print(f'Prepared {len(chunks)} chunks from {len(catalog)} documents. Restart application and ingest.')
if __name__=='__main__':prepare()
