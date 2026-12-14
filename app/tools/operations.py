import csv,datetime,collections
from app.config import DATA,STORAGE
FILES={'attendance':['date','department','visits'],'inventory':['item','quantity','threshold','unit'],'services':['service','day','opens','closes','location'],'referrals':['service','facility','notes']}
def rows(name):
 p=STORAGE/(name+'.csv');p=p if p.exists() else DATA/(name+'.csv')
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def calculate_service_volume(start='',end='',department=''):
 for d in (start,end):
  if d:datetime.date.fromisoformat(d)
 if start and end and start>end:raise ValueError('Start date must precede end date')
 r=[x for x in rows('attendance') if (not start or x['date']>=start) and (not end or x['date']<=end) and (not department or department.lower() in x['department'].lower())]; d=collections.Counter(); days=collections.Counter()
 for x in r:d[x['department']]+=int(x['visits']);days[x['date']]+=int(x['visits'])
 return {'total':sum(d.values()),'departments':dict(d),'daily':dict(sorted(days.items())),'records':len(r),'period':[start or 'all',end or 'all'],'source':'attendance.csv (synthetic / uploaded sample data)'}
def check_stock_threshold():
 r=[dict(x,quantity=int(x['quantity']),threshold=int(x['threshold'])) for x in rows('inventory')]
 for x in r:x.update(status='Out of stock' if x['quantity']==0 else 'Low stock' if x['quantity']<x['threshold'] else 'Available',shortfall=max(0,x['threshold']-x['quantity']))
 return {'items':r,'low':sum(x['status']=='Low stock' for x in r),'out':sum(x['status']=='Out of stock' for x in r),'source':'inventory.csv (synthetic stock records)'}
def find_service_schedule(day='',service=''):
 return {'items':[x for x in rows('services') if (not day or day.lower()==x['day'].lower()) and (not service or service.lower() in x['service'].lower())],'source':'services.csv (sample schedule; not real opening hours)'}
def get_referral_information(service=''):
 return {'items':[x for x in rows('referrals') if not service or service.lower() in x['service'].lower()],'source':'referrals.csv (fictional directory; not for patient routing)'}
def generate_facility_summary(start='',end=''):
 return {'attendance':calculate_service_volume(start,end),'inventory':check_stock_threshold(),'schedules':find_service_schedule(),'source':'synthetic operational records'}
def simulate_delivery(item,delivery):
 if not isinstance(delivery,int) or delivery<0:raise ValueError('Delivery must be a nonnegative integer')
 for x in check_stock_threshold()['items']:
  if x['item'].lower()==item.lower():return {'item':x['item'],'current':x['quantity'],'delivery':delivery,'projected':x['quantity']+delivery,'source':'inventory.csv (synthetic stock records)'}
 raise ValueError('Unknown item')
def validate_rows(name,records):
 if name not in FILES or not records:raise ValueError('Unknown or empty dataset')
 seen=set()
 for x in records:
  if set(x)!=set(FILES[name]) or any(not str(v).strip() for v in x.values()):raise ValueError('Unexpected, missing or empty fields; no patient data allowed')
  key=tuple(x[k] for k in FILES[name][:2]) if name!='inventory' else x['item'].lower()
  if key in seen:raise ValueError('Duplicate record')
  seen.add(key)
  if name=='attendance':
   datetime.date.fromisoformat(x['date'])
   if int(x['visits'])<0:raise ValueError('Negative visits')
  if name=='inventory' and (int(x['quantity'])<0 or int(x['threshold'])<0):raise ValueError('Negative stock')
  if name=='services':
   if x['day'] not in ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']:raise ValueError('Invalid day')
   if datetime.time.fromisoformat(x['opens'])>=datetime.time.fromisoformat(x['closes']):raise ValueError('Invalid time range')
 return len(records)
