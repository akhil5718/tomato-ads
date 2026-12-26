create table daily as
with u as (
select date,restaurant_id,platform,app_version,payment_method,count(*) attempts,sum(status='delivered') orders,sum(status='cancelled') cancelled,sum(status='payment_failed') failed,sum(iif(status='delivered',items_value_inr,0)) gmv,0 clicks,0 spend,0 converted,0 attributed,0 revenue,0 served,0 viewable from orders group by 1,2,3,4,5
union all select date,restaurant_id,platform,null,null,0,0,0,0,0,count(*),sum(cost_inr),sum(conversions>0),sum(conversions),sum(revenue),0,0 from ads group by 1,2,3
union all select date,restaurant_id,null,null,null,0,0,0,0,0,0,0,0,0,0,sum(impressions),sum(viewable_impressions) from impressions group by 1,2)
select u.*,r.city,cuisine,early,advertiser,week from u join restaurants r using(restaurant_id) join calendar using(city,date);
create index dw on daily(week);
create index dr on daily(restaurant_id);
create index dc on daily(city);
create table summary as select week,city,cuisine,restaurant_id,early,advertiser,sum(attempts) attempts,sum(orders) orders,sum(cancelled) cancelled,sum(failed) failed,sum(gmv) gmv,sum(clicks) clicks,sum(spend) spend,sum(converted) converted,sum(attributed) attributed,sum(revenue) revenue,sum(served) served,sum(viewable) viewable from daily group by 1,2,3,4;
