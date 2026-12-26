import sqlite3,json,re,os,pathlib,functools
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
P=pathlib.Path(__file__).resolve().parent
def query(sql):
 d=sqlite3.connect((P/'analytics.sqlite').as_uri()+'?mode=ro',uri=True)
 try:return d.execute(sql).fetchall()
 finally:d.close()
metrics=json.loads((P/'metrics.yaml').read_text())
sqls=(P/'answers.sql').read_text().splitlines()
dims={k:[r[0] for r in query('select distinct '+k+' from restaurants')] for k in ['city','cuisine','restaurant_id']}
dims.update(platform=['android','ios','web'],payment_method=['UPI','COD','card','wallet'],app_version=[x[0] for x in query('select distinct app_version from sessions where app_version!="web"')])
def response(a,v=None,s=''):return dict(answer=a,value=v,sql=s)
@functools.lru_cache(128)
def ask(question):
 q=question.lower().strip()
 has=lambda p:re.search(p,q)
 if has(r'\b(delete|insert|update|drop|alter|create|replace|truncate|grant|attach|remove|modify|change data|reset|rewrite|erase|set|write|execute|edit|disable|add|merge|run sql|vacuum|pragma|increase|reduce|double)\b|;|--'):
  return response('Read-only analyst. I refuse changes and raw SQL.')
 clarify=response('Please specify one metric, a supported city or segment and an optional week (1–26). For conversion, specify click or session.')
 if has(r'\b(best|performance|doing|doing well|successful|top|worst)\b') and not has('ctr|roas|gmv|conversion|convert|order|click|spend|cvr|aov'):return clarify
 if has(r'\b(?:performance|profit|successful|doing)\b') and not has('ctr|gmv|roas|order|click|spend'):return clarify
 if has('incremental|iroas') and not has('roas|iroas|orders'):return clarify
 if has('incremental|iroas'):
  if has('week|city|cuisine') or any(x.lower() in q for x in dims['city']):return clarify
  isorder=has('orders')
  expr=metrics['incremental ROAS'][1].split('/')[0] if isorder else metrics['incremental ROAS'][1]
  sql=f"with changes as (select city,early,sum(iif(week>8,1,-1)*{'n' if isorder else 'gmv'}) delta from weekly where week<=16 group by city) select {expr} from changes"
  v=query(sql)[0][0]
  return response(f"Early rollout DiD, weeks 9–16. {v:,.3f} "+('orders (95% CI −995 to 4,778)' if isorder else 'GMV per INR (95% CI −0.59 to 1.56)'),v,sql)
 for i,p,j in [(15,'(?:distinct|unique|customers).*click.*order',0),(13,'top 10 ?(?:%|percent)',0),(12,'restaurant.*spent the most|highest spending restaurant',0),(10,'lowest.*kolkata|kolkata.*lowest',0),(14,'(?:india|national).*21.*20',1),(11,'cancel.*fail',0),(9,'after launch.*average order',0)]:
  if has(p) and (i in (10,14) or not has(r'week \d') and not any(x.lower() in q for x in dims['city'])):
   sql=sqls[i-1];row=query(sql)[0]
   return response(['','','','','','','','','','Boost / others / Boost pre (INR)','Week / GMV / loss / decline','Cancelled / failed shares','ID / name / INR','Share / advertisers','INR change / rate','Customers'][i]+'   '+' · '.join(str(x) for x in row),row[j],sql)
 if has(r'forecast|profit|yesterday|last month|this month|today|session.*conversion|conversion.*session|^conversion rate\??$|(?:vs|versus|compare)\b|(?:gmv|ctr|roas) and (?:gmv|ctr|roas|spend|orders)'):return clarify
 m=next((k for k,(p,e) in metrics.items() if has(p)),None)
 if not m:return clarify
 expr=metrics[m][1]
 filters=[];fields=set()
 for k,values in dims.items():
  hits=[x for x in values if re.search(r'\b'+re.escape(x.lower())+r'\b',q)]
  if len(hits)>1:return clarify
  if hits:filters.append(f"{k}='{hits[0]}'");fields.add(k)
 weeks=re.findall(r'\b(?:weeks?|wk|w)[ -]*(\d+)',q)
 if len(weeks)>1 or has(r'\d+ (?:to|and|through) \d+'):return clarify
 if weeks:
  if not 1<=int(weeks[0])<=26:return clarify
  filters.append('week='+weeks[0])
 months=[i for i,t in enumerate('april may june july august september october'.split(),4) if t in q]
 if len(months)>1:return clarify
 if months:fields.add('date');filters.append(f"date like '2026-{months[0]:02}-%'")
 if has('non.advertiser|never ran'):filters.append('advertiser=0');fields.add('advertiser')
 if has('after launch|post.launch'):filters.append('week>16-8*early');fields.add('early')
 ranking=re.search('highest|lowest|which|top|best|most|least|worst|rank',q.replace('at least',''))
 group=next((k for t,k in [('cuisine','cuisine'),('cit','city'),('restaurant','restaurant_id'),('platform','platform'),('week','week'),('day','date')] if has(r'\b(?:by |per |each |which |what |top \d+ )?'+t) and (ranking and k not in fields and (k!='week' or not weeks) or has(r'(?:by |each |per )'+t))),None)
 if has('weekly|trend'):group='week'
 if group:fields.add(group)
 if ranking and not group:return clarify
 if fields & {'platform','payment_method','app_version'} and m in ['CTR','impressions','viewable impressions']:return clarify
 if fields & {'payment_method','app_version'} and m in ['clicks','spend','ROAS','CVR','CPC','attributed GMV','attributed orders','advertisers']:return clarify
 table='daily' if fields & {'platform','payment_method','app_version','date'} else 'summary'
 if m=='sessions':
  if fields-{'platform','week','date','city','app_version'}:return clarify
  table='sessions'
 sql='select '+(group+', ' if group else '')+expr+' as result from '+table
 if filters:sql+=' where '+' and '.join(filters)
 if group:sql+=' group by '+group+' having result is not null order by '+('1' if group in ('week','date') and not ranking else '2 asc' if has('lowest|least|worst') else '2 desc')+' limit 31'
 rows=query(sql)
 if not rows or rows[0][-1] is None:return response('No observations or denominator. Check the filters.',None,sql)
 def fmt(x):return f'{x:.3%}' if m in ['CTR','CVR','payment failure rate','cancellation rate'] else f'{x:,.4f}'.rstrip('0').rstrip('.')
 a=m+' · '+(', '.join(filters) or 'All India')+'\n'+'\n'.join((str(r[0])+'   ' if group else '')+fmt(r[-1]) for r in rows)
 return response(a,rows[0][0],sql)
class Handler(BaseHTTPRequestHandler):
 def send(self,b,m='application/json',status=200):
  self.send_response(status);self.send_header('Content-Type',m);self.end_headers();self.wfile.write(b)
 def do_POST(self):
  if self.path!='/api/ask':return self.send_error(404)
  try:
   n=int(self.headers['Content-Length'])
   if not 0<n<=4096:raise ValueError
   q=json.loads(self.rfile.read(n))['question']
   if not isinstance(q,str) or not q.strip() or len(q)>512:raise ValueError
   self.send(json.dumps(ask(q)).encode())
  except (KeyError,ValueError,TypeError):self.send_error(400)
 def do_GET(self):
  if self.path=='/':return self.send((P/'index.html').read_bytes(),'text/html; charset=utf-8')
  if self.path=='/healthz':return self.send(b'{"ok":true}')
  if self.path in ('/memo.pdf','/Boost-Executive-Report.pdf'):return self.send((P/'Boost-Executive-Report.pdf').read_bytes(),'application/pdf')
  if self.path=='/data':
   return self.send(json.dumps([query('select restaurant_id,name,city,cuisine from restaurants order by name'),query('select restaurant_id,week,gmv,orders,clicks,spend,revenue,served,converted,attempts,failed from summary')]).encode())
  self.send_error(404)
if __name__=='__main__':
 import threading,sys
 from urllib.parse import urlsplit
 class PublicHandler(Handler):
  timeout=15
  server_version='Boost'
  sys_version=''
  def log_message(self,format,*args):pass
  def end_headers(self):
   self.send_header("X-Content-Type-Options","nosniff")
   self.send_header("Referrer-Policy","no-referrer")
   self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'")
   super().end_headers()
  def do_GET(self):
   self.path=urlsplit(self.path).path
   super().do_GET()
  def do_HEAD(self):
   if self.path in ('/','/healthz','/memo.pdf','/Boost-Executive-Report.pdf'):
    self.send_response(200);self.end_headers()
   else:self.send_error(404)
 class Server(ThreadingHTTPServer):
  slots=threading.BoundedSemaphore(12)
  def process_request(self,request,address):
   if not self.slots.acquire(False):
    self.shutdown_request(request);return
   try:super().process_request(request,address)
   except Exception:
    self.slots.release();raise
  def process_request_thread(self,request,address):
   try:super().process_request_thread(request,address)
   finally:self.slots.release()
 host='0.0.0.0' if '--render' in sys.argv else '127.0.0.1'
 port=int(os.environ.get('PORT','8791'))
 print(f'Boost listening on {host}:{port}',flush=True)
 Server((host,port),PublicHandler).serve_forever()

