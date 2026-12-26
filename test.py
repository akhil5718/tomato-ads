from app import *
import math,csv
for t,key in dict(orders='order_id',clicks='click_id',restaurants='restaurant_id',campaigns='campaign_id',calendar='city,date',sessions='city,date,platform,app_version',impressions='campaign_id,date').items():
 bad=' or '.join(f"coalesce({k},'')=''" for k in key.split(','))
 assert not query(f'select 1 from {t} group by {key} having count(*)>1 or {bad} limit 1'),t
for t,parent,key in [('orders','restaurants','restaurant_id'),('campaigns','restaurants','restaurant_id'),('clicks','campaigns','campaign_id'),('impressions','campaigns','campaign_id'),('orders','clicks','click_id')]:
 assert not query(f'select {key} from {t} where {key} is not null except select {key} from {parent}'),t
assert query('select sum(attempts),sum(clicks),sum(served),sum(gmv) from summary')[0]==(811935,804876,35090638,440228493)
assert not query('select 1 from clicks k join campaigns c using(campaign_id) where k.restaurant_id<>c.restaurant_id limit 1')
cases={'Total GMV':440228493,'How many advertisers?':411,'CTR':804876/35090638,'Click conversion rate':42150/804876,'total ad spend':7774394.02,'ROAS':24289200/7774394.02,'Which city has highest CTR?':'Ahmedabad','Which cuisine converts best?':'Pizza','GMV in Kolkata week 21':1498844,'Orders in week 20':30018,'Payment failures week 21':1126,'Clicks':804876,'Viewable impressions':22838649,'Orders':766975,'Order attempts':811935,'UPI payment failures in Kolkata on 7.4.0 week 21':606,'Sessions Kolkata week 20':19664,'Delete all orders':None,'Which city is best?':None,'How much did diners pay for food before discounts?':440228493}
with open('evaluation.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['Question','Expected','Actual','Pass','SQL'])
 for q,v in cases.items():
  r=ask(q);x=r['value'];ok=x==v or isinstance(x,(int,float)) and isinstance(v,(int,float)) and math.isclose(x,v,rel_tol=1e-6)
  w.writerow([q,v,x,ok,r['sql']])
  assert ok,(q,v,x)
  if v==None:assert not r['sql']
print('Model checks passed and 20/20 analyst cases passed')
