"""Native Streamlit dashboard. Launch service.py for the API on the same port."""
import streamlit as st
from analyst import P, ask, query
from views import dashboard, fmt, chart

st.set_page_config(page_title='Tomato | Boost',page_icon='🍅',layout='wide')
st.sidebar.title('Tomato · Boost')
view=st.sidebar.radio('Workspace',['Ads team','Restaurant','Ask Boost'])
st.sidebar.caption('6 Apr – 4 Oct 2026 · IST · INR')
st.sidebar.download_button('CFO memo and results', (P/'Boost-Executive-Report.pdf').read_bytes(),
                           file_name='Boost-Executive-Report.pdf',mime='application/pdf')
if view=='Ask Boost':
    st.title('Ask Boost')
    st.write('Ask for a metric by city, cuisine, week or restaurant ID. Conversion uses the last eligible click within 24 hours.')
    st.caption('Examples · GMV in Kolkata by week · CTR by city · Which cuisine converts best? · Incremental ROAS')
    with st.form('questions'):
        q=st.text_input('Question','GMV in Kolkata by week',max_chars=512)
        submitted=st.form_submit_button('Ask')
    if submitted: st.session_state['asked']=q.strip()
    q=st.session_state.get('asked','GMV in Kolkata by week')
    result=ask(q)
    if result['sql']:
        st.subheader(q)
        st.text(result['answer'])
        data=chart(result,q)
        if data:
            st.bar_chart(data,x='Segment',y='Value',sort=False)
            st.caption('Ratios use fractions in charts. A single headline may include its weekly trend.')
        st.markdown('**Executed SQL for the answer**')
        st.code(result['sql'],language='sql')
    else:
        st.info(result['answer'])
    st.caption('Rule-based analyst. Check the SQL for scope, especially with unusual phrasing.')
else:
    merchant=view=='Restaurant'
    city=restaurant=None
    if merchant:
        labels={r:f'{n} · {c} · {r}' for r,n,c in query('select restaurant_id,name,city from restaurants order by name')}
        ids=list(labels)
        restaurant=st.sidebar.selectbox('Restaurant',ids,index=ids.index('RCHE093'),format_func=labels.get)
        st.title(labels[restaurant])
        st.caption('Demo selector across all restaurants. Attributed sales may include repeat customers who would have ordered anyway.')
    else:
        st.title('Boost performance')
        cities=[r[0] for r in query('select distinct city from restaurants order by city')]
        city=st.sidebar.selectbox('City',['All cities']+cities)
        if city=='All cities':city=None
        st.info('Early rollout across four cities · 3.00× attributed ROAS and 0.48× estimated incremental ROAS (95% interval −0.59 to 1.56). This study estimate is fixed across filters.')
    week=st.sidebar.selectbox('KPI week',list(range(27)),format_func=lambda w:f'Week {w}' if w else 'All weeks')
    cards,series,cities,flags,forecast=dashboard(city,restaurant,week)
    keys=['GMV','Orders','Spend','Attributed GMV' if merchant else 'CTR','ROAS','CVR']
    for col,k in zip(st.columns(3),keys[:3]): col.metric(k,fmt(k,cards[k]))
    for col,k in zip(st.columns(3),keys[3:]): col.metric(k,fmt(k,cards[k]))
    for flag in flags: st.warning(flag)
    st.subheader('Weekly performance')
    metric=st.selectbox('Trend metric',list(cards))
    factor=100 if metric in ('CTR','CVR','Failure') else 1
    axis=metric+(' (%)' if factor==100 else '')
    st.bar_chart([{'Week':w,axis:None if t[metric] is None else factor*t[metric]} for w,t in series.items()],x='Week',y=axis)
    point,lo,hi=forecast
    st.caption(f'Trend uses all 26 weeks. W27 GMV forecast INR {point:,.0f} ({lo:,.0f}–{hi:,.0f}). Four-week mean with the historical 90th percentile of absolute errors over 22 rolling checks.')
    table={w:t for w,t in series.items() if not week or week==w} if merchant else cities
    st.dataframe([{('Week' if merchant else 'City'):name,**{k:fmt(k,v) for k,v in t.items()}} for name,t in table.items()],hide_index=True)
    st.caption('GMV includes delivered food before discounts. ROAS uses attributed GMV per INR spent. CTR uses served impressions. CVR counts clicks leading to delivery within 24 hours. Payment alerts require at least 20 attempts and over 8% failures.')
