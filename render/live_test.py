"""Run with python app.py running locally on port 8791."""
import csv,json,http.client,math
def call(path,body=None,status=200):
 c=http.client.HTTPConnection("127.0.0.1",8791,timeout=60)
 try:
  c.request("GET" if body is None else "POST",path,body,{"Content-Type":"application/json"})
  r=c.getresponse()
  assert r.status==status,(path,r.status)
  return r.read()
 finally:c.close()
assert b'Ask Boost' in call('/')
restaurants,rows=json.loads(call('/data'))
assert len(restaurants)==1080 and sum(r[2] for r in rows)==440228493
assert call('/memo.pdf').startswith(b'%PDF')
for bad in ['{}','{','{"question":3}','x'*4097]:call('/api/ask',bad,400)
call('/api/unknown','{}',404)
def check(q,v):
 result=json.loads(call('/api/ask',json.dumps({'question':q})))
 assert set(result)=={'answer','value','sql'} and result['answer']
 x=result['value']
 if v is None:
  assert x is None and not result['sql']
  assert ('refuse' if 'delete' in q.lower() else 'specify') in result['answer'].lower()
 else:
  assert result['sql'].lower().startswith(('select','with'))
  assert x==v or isinstance(x,(float,int)) and isinstance(v,(float,int)) and math.isclose(x,v,rel_tol=1e-6),(q,v,x)
cases=list(csv.DictReader(open('evaluation.csv')))
assert len(cases)==20
for case in cases:
 v=case['Expected'] or None
 try:v=float(v)
 except (ValueError,TypeError):pass
 check(case['Question'],v)
print('20/20 live evaluation cases passed')
expected=[440228493,411,804876/35090638,42150/804876,7774394.02,24289200/7774394.02,'Ahmedabad','Pizza',573.5547135,21,.039485919,'RCHE093',.19256198697,.006651599077,34483]
questions=[q.split('. ',1)[1].strip() for q in open('questions.md') if q[0].isdigit()]
assert len(questions)==15
for q,v in zip(questions,expected):check(q,v)
print('15/15 business headlines, dashboard, data, PDF and invalid requests passed')
assert call('/Boost-Executive-Report.pdf')==call('/memo.pdf')
assert json.loads(call('/healthz'))['ok']
assert b'Boost-Executive-Report.pdf' in call('/?preview=1')
for path in ['/analytics.gz','/analytics.sqlite','/app.py','/.git/config','/answers.sql']:
 call(path,None,404)
for q in ['DROP TABLE orders','UPDATE campaigns SET bid=0','INSERT INTO orders','DELETE FROM orders']:
 r=json.loads(call('/api/ask',json.dumps({'question':q})))
 assert r['value'] is None and not r['sql'] and 'refuse' in r['answer']
print('Health, report alias, dashboard links, restricted paths and write refusals passed')
