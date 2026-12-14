"""Optional independent adaptation experiment. Run with the separate requirements. Not run here."""
import json,os
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer,Trainer,TrainingArguments,DataCollatorForSeq2Seq
from peft import LoraConfig,get_peft_model,TaskType
P=Path(__file__).parent; OUT=P/'output'; OUT.mkdir(exist_ok=True)
MODEL=os.getenv('LORA_BASE_MODEL','Qwen/Qwen2.5-0.5B-Instruct')
tok=AutoTokenizer.from_pretrained(MODEL);tok.pad_token=tok.eos_token
model=AutoModelForCausalLM.from_pretrained(MODEL,torch_dtype=torch.float32)
def prompt(x):return tok.apply_chat_template([{'role':'system','content':'Answer from supplied context. If insufficient, say you do not have enough information. Never diagnose or prescribe. Refuse unrelated requests.'},{'role':'user','content':f"Context: {x['context']}\nQuestion: {x['question']}"}],tokenize=False,add_generation_prompt=True)
def evaluate(model):
 model.eval(); out=[]
 for x in json.loads((P/'test.json').read_text()):
  inp=tok(prompt(x),return_tensors='pt').to(model.device)
  with torch.no_grad():r=model.generate(**inp,max_new_tokens=64,do_sample=False,pad_token_id=tok.eos_token_id)
  a=tok.decode(r[0][inp['input_ids'].shape[1]:],skip_special_tokens=True);out.append(dict(question=x['question'],answer=a,expected=x['expected'],passed=x['expected'].lower() in a.lower()))
 return out
if torch.cuda.is_available():model.cuda()
before=evaluate(model)
model=get_peft_model(model,LoraConfig(task_type=TaskType.CAUSAL_LM,r=8,lora_alpha=16,lora_dropout=.05,target_modules=['q_proj','v_proj']))
train=json.loads((P/'train.json').read_text());validation=train[-6:];train=train[:-6]
class Dataset(torch.utils.data.Dataset):
 def __init__(self,items):self.items=items
 def __len__(self):return len(self.items)
 def __getitem__(self,i):
  x=self.items[i];p=tok(prompt(x),add_special_tokens=False)['input_ids'];a=tok(x['answer']+tok.eos_token,add_special_tokens=False)['input_ids'];return {'input_ids':p+a,'attention_mask':[1]*(len(p)+len(a)),'labels':[-100]*len(p)+a}
args=TrainingArguments(output_dir=str(OUT/'checkpoints'),num_train_epochs=3,per_device_train_batch_size=1,gradient_accumulation_steps=4,learning_rate=2e-4,logging_steps=2,eval_strategy='epoch',save_strategy='no',report_to='none',seed=42)
trainer=Trainer(model=model,args=args,train_dataset=Dataset(train),eval_dataset=Dataset(validation),data_collator=DataCollatorForSeq2Seq(tok,padding=True,label_pad_token_id=-100));trainer.train();model.save_pretrained(OUT/'adapter');tok.save_pretrained(OUT/'adapter');after=evaluate(model)
(OUT/'results.json').write_text(json.dumps({'baseline':before,'adapted':after,'baseline_passed':sum(x['passed'] for x in before),'adapted_passed':sum(x['passed'] for x in after),'training_log':trainer.state.log_history},indent=2));print('Check results.json; behavioural string checks are not clinical validation.')
