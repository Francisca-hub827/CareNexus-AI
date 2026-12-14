"""Run only after configuring hosted credentials. Actual full-pipeline smoke checks; may incur charges."""
import json
from app.config import KEY,STORAGE
from app.services.ai import answer
from app.rag.retrieval import store
from app.services.db import init
if __name__=='__main__':
 if not KEY:raise SystemExit('Set the LLM API key first; no hosted evaluation was run.')
 init();print('Chroma record count:',store().count())
 cases=[('What are the strategic objectives of the National Digital Health Roadmap?','roadmap','ok'),('What is the role of digital technologies in primary health care?','primary','ok'),('Which supplies are running low?','','ok'),('What time should I go to bed?','','out_of_scope'),('What is the hospital consultation fee?','','insufficient_evidence'),('What medicine should I give my child?','','clinical_restriction')]
 results=[]
 for q,d,e in cases:
  r=answer(q,d,{'id':-1,'role':'admin'});results.append({'question':q,'expected_status':e,'actual_status':r['status'],'passed_status':r['status']==e,'answer':r['answer'],'sources':r['sources'],'method':r['method']});print(q,r['status'],r['method'])
 (STORAGE/'live-evaluation.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print('Review source passages and numeric accuracy manually before reporting answer quality. Status matches are not factual accuracy.')
