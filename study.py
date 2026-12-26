import sqlite3,statistics as st,math,csv,pathlib
d=sqlite3.connect('boost.db')
def run(q):return d.execute(q).fetchall()
def one(q):return run(q)[0]
with open('answers.csv','w',newline='') as f:
 w=csv.writer(f);questions=[s.strip() for s in open('questions.md') if s[0].isdigit()];w.writerow(['Question','Answer','SQL'])
 for i,q in enumerate(open('answers.sql'),1):
  if q.strip():
   c=d.execute(q);a=' | '.join(f'{k[0]}={v:.12g}' if isinstance(v,float) else f'{k[0]}={v}' for k,v in zip(c.description,c.fetchone()))
   print(i,a);w.writerow([questions[i-1],a,q.strip()])
rows=run('select * from weekly')
cities={c:e for c,e,*_ in rows}
spend,rev,attr=one('select sum(cost_inr),sum(revenue),sum(conversions) from ads where early and week between 9 and 16')
print('spend rev attr',spend,rev,attr)
for j in [3,4]:
 for start,L in [(1,8),(1,4),(1,7)]:
  groups=[[],[]]
  for c,e in cities.items():
   a,b=[sum(r[j] for r in rows if r[0]==c and t<=r[2]<t+L) for t in [start,9 if L==7 else start+L]]
   groups[e].append(b-a)
  est=4*(st.mean(groups[1])-st.mean(groups[0]))
  half=3.18245*4*math.sqrt(sum(st.variance(g)/len(g) for g in groups))
  print(j,start,L,*[round(v,3) for v in [est,est-half,est+half,est/spend,half/spend]])
print('trends',run('select week,round(avg(iif(early,n,null))-avg(iif(not early,n,null))) from weekly where week<=16 group by week'))
print('pre levels',run('select early,avg(n),avg(gmv) from weekly where week<=8 group by early'))
print('checks',one('select count(*),sum(impressions),sum(viewable_impressions) from impressions'),one('select sum(cost_inr),sum(revenue),sum(conversions),count(*) from ads'),one("select count(*),sum(status='delivered'),sum(customer_id='') from orders"))
print('outside',one("select count(*),sum(cost_inr) from ads join campaigns using(campaign_id) where date not between start_date and end_date"))
print('timing',run("select date,count(*),sum(status='payment_failed') from orders where city='Kolkata' and payment_method='UPI' and app_version='7.4.0' group by date limit 10"))
