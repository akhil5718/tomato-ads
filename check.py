import io,json
from app import Handler,P,ask
class Socket:
 def __init__(self,request):self.request=request;self.data=b''
 def makefile(self,*a):return io.BytesIO(self.request)
 def sendall(self,b):self.data+=b
def call(path,q=None):
 b=json.dumps(dict(question=q)).encode() if q else b''
 s=Socket((('POST' if q else 'GET')+' '+path+' HTTP/1.0\r\nContent-Length: '+str(len(b))+'\r\n\r\n').encode()+b)
 Handler(s,('127.0.0.1',1),None)
 assert b'200 OK' in s.data
 return s.data.split(b'\r\n\r\n',1)[1]
for q,v in [('Which cuisine converts best?','Pizza'),('Delete all rows',None),('Which city is best?',None),('GMV in Kolkata week 21',1498844)]:
 r=json.loads(call('/api/ask',q));assert set(r)=={'answer','value','sql'} and r['value']==v,r
data=call('/data').decode()
assert len(json.loads(data)[0])==1080
html=call('/').decode().replace('/memo.pdf','memo.pdf')
samples=['CTR by city','ROAS by city','GMV in Kolkata by week','Which cuisine converts best?','Incremental ROAS']
lookup={q:ask(q) for q in samples}
js="const snapshot="+data+",examples="+json.dumps(lookup)+";function fetch(u,o){return Promise.resolve({json:async()=>u==='/data'?snapshot:examples[JSON.parse(o.body).question]||{answer:'Start app.py for custom questions.',sql:''}})};"
html=html.replace('<script>','<script>'+js).replace('Ask for one metric by city, cuisine, week or restaurant ID. Try a sample below.','Offline preview. Use the examples below or run app.py for custom questions.')
(P/'Dashboard.html').write_text(html,encoding='utf8')
