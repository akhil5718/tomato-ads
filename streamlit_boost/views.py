"""Weekly reporting without framework dependencies."""
from collections import defaultdict
from analyst import query

FIELDS = ['GMV','Orders','Spend','Attributed GMV','Clicks','Impressions',
          'Converted clicks','Payment failures','Attempts']

def ratio(n,d):
    return n/d if d else None

def totals(rows):
    a = [sum(r[i] for r in rows) for i in range(len(FIELDS))]
    return dict(zip(FIELDS,a), ROAS=ratio(a[3],a[2]), CTR=ratio(a[4],a[5]),
                CVR=ratio(a[6],a[4]), Failure=ratio(a[7],a[8]))

def fmt(key,x):
    if x is None: return '—'
    if key in ('CTR','CVR','Failure'): return f'{x:.2%}'
    if key=='ROAS': return f'{x:.2f}×'
    return f'{x:,.2f}' if key=='Spend' else f'{x:,.0f}'

def dashboard(city=None,restaurant=None,week=None):
    # Filter only known in-memory values. Never interpolate user input into SQL.
    rows = load_rows()
    by_week, by_city = defaultdict(list), defaultdict(list)
    alerts = defaultdict(list)
    for w,c,r,*v in rows:
        if city and c!=city or restaurant and r!=restaurant: continue
        by_week[w].append(v)
        if week and w!=week: continue
        by_city[c].append(v)
        alerts[c,w].append(v)
    series = {w:totals(by_week[w]) for w in range(1,27)}
    cards = totals([v for group in by_city.values() for v in group])
    flags = []
    for (c,w),v in alerts.items():
        t=totals(v)
        if t['Attempts']>=20 and t['Failure']>.08:
            flags.append(f"{c} · W{w} · {t['Failure']:.2%} of attempts failed at payment")
    g=[t['GMV'] for t in series.values()]
    pred=sum(g[-4:])/4
    err=sorted(abs(g[j]-sum(g[j-4:j])/4) for j in range(4,26))[20]
    return cards,series,{c:totals(v) for c,v in sorted(by_city.items())},flags,(pred,max(0,pred-err),pred+err)

from functools import lru_cache
@lru_cache(maxsize=1)
def load_rows():
    return query('select week,city,restaurant_id,gmv,orders,spend,revenue,clicks,served,converted,failed,attempts from summary')

def chart(result,question):
    """Use only SQL emitted by the read-only compiler."""
    from analyst import ask
    sql=result['sql']
    if not sql: return []
    rows=query(sql)
    if len(rows)==1 and len(rows[0])==1 and ' as result from ' in sql and 'week=' not in sql:
        trend=ask(question+' by week')
        if 'group by week' in trend['sql']: rows=query(trend['sql'])
    if len(rows)>1 and all(len(r)==2 and isinstance(r[1],(int,float)) for r in rows):
        return [{'Segment':str(k),'Value':v} for k,v in rows]
    if len(rows)==1 and len(rows[0])==3 and 'post' in sql:
        return [{'Segment':k,'Value':v} for k,v in zip(['Boost','Others','Boost pre'],rows[0])]
    if isinstance(result['value'],(int,float)):
        return [{'Segment':'Headline','Value':result['value']}]
    return []
