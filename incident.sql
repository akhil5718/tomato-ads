-- Weekly bridge, in substitution order
with s as (select week,sum(sessions) t from sessions where city='Kolkata' group by week),
x as (select week,t,n,gmv,n*1.0/t c,gmv*1.0/n a from weekly join s using(week) where city='Kolkata')
select y.gmv-x.gmv change,(y.t-x.t)*x.c*x.a traffic,y.t*(y.c-x.c)*x.a conversion,y.n*(y.a-x.a) basket from x join x y on y.week=x.week+1 where x.week=20;
select week,platform,app_version,payment_method,count(*) attempts,sum(status='payment_failed') failures,sum(status='delivered') delivered from orders where city='Kolkata' and week between 20 and 22 group by 1,2,3,4;
with a as (select app_version='7.4.0' affected,count(*) n,sum(status='payment_failed') f,sum(status='delivered') d,sum(iif(status='payment_failed',items_value_inr,0)) lost from orders where city='Kolkata' and week=21 and platform='android' and payment_method='UPI' group by 1)
select (x.f-x.n*1.0*y.f/y.n)*y.d/(y.n-y.f) recovered,(x.f-x.n*1.0*y.f/y.n)*y.d/(y.n-y.f)*x.lost/x.f gmv from a x join a y where x.affected and not y.affected;
select week,sum(rain_mm),sum(is_festival='True') from calendar where city='Kolkata' and week in (20,21) group by week;
