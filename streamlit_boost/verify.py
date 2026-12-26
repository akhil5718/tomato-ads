"""Offline checks for a prepared deployment. Requires only Python."""
from pathlib import Path
import csv,math
P=Path(__file__).resolve().parent
for script in P.glob('*.py'):
    compile(script.read_text(encoding='utf8'),str(script),'exec')
from analyst import ask,query
from views import dashboard,chart
assert query('pragma quick_check')==[('ok',)]
a,s,c,f,p=dashboard()
assert a['GMV']==440228493 and len(s)==26 and len(c)==9 and len(f)==1
assert math.isclose(a['ROAS'],3.12425636487) and p[1]<=p[0]<=p[2]
assert dashboard('Kolkata',week=21)[0]['GMV']==1498844
assert round(dashboard(restaurant='RCHE093')[0]['Spend'],2)==40783.67
assert len(chart(ask('CTR by city'),'CTR by city'))==9
assert len(chart(ask('GMV in Kolkata by week'),'GMV in Kolkata by week'))==26
def check(q,v):
    r=ask(q)
    x=r['value']
    assert x==v or isinstance(x,(float,int)) and isinstance(v,(float,int)) and math.isclose(x,v,rel_tol=1e-6),(q,v,x)
    if v is None:assert not r['sql']
    else:assert r['sql'] and r['answer']
with (P/'evaluation.csv').open(encoding='utf8') as f:
    cases=list(csv.DictReader(f))
assert len(cases)==20
for row in cases:
    v=row['Expected'] or None
    try:v=float(v)
    except (ValueError,TypeError):pass
    check(row['Question'],v)
expected=[440228493,411,804876/35090638,42150/804876,7774394.02,24289200/7774394.02,'Ahmedabad','Pizza',573.5547135,21,.039485919,'RCHE093',.19256198697,.006651599077,34483]
qs=[l.split('. ',1)[1] for l in (P/'questions.md').read_text(encoding='utf8').splitlines() if l and l[0].isdigit()]
assert len(qs)==15
for q,v in zip(qs,expected):check(q,v)
print('Syntax, SQLite, dashboards, chart data, 20 evaluation cases and 15 business headlines passed.')
