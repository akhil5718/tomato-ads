create table restaurants as select *,city in ('Bengaluru','Chennai','Hyderabad','Pune') early, restaurant_id in (select restaurant_id from raw_campaigns) advertiser from raw_restaurants;
create table campaigns as select * from raw_campaigns;
create table calendar as select *,1+cast((julianday(date)-julianday('2026-04-06'))/7 as int) week from raw_calendar;
create unique index day on calendar(city,date);
create unique index rid on restaurants(restaurant_id);
create unique index cid on campaigns(campaign_id);
create table clicks as select k.*,restaurants.city,cuisine,early,date(click_ts) date,week from raw_ad_clicks k join restaurants using(restaurant_id) join calendar on calendar.city=restaurants.city and calendar.date=date(click_ts);
create unique index kid on clicks(click_id);
create index match on clicks(customer_id,restaurant_id,click_ts);
create table orders as select o.order_id,o.restaurant_id,o.customer_id,r.city,o.order_ts,o.platform,o.app_version,o.payment_method,o.items_value_inr,o.delivery_fee_inr,o.discount_inr,o.status,advertiser,early,cuisine,date(order_ts) date,week,
(select click_id from clicks k where k.restaurant_id=o.restaurant_id and k.customer_id=o.customer_id and k.click_ts between datetime(o.order_ts,'-24 hours') and o.order_ts order by click_ts desc,click_id desc limit 1) click_id
from (select order_id,restaurant_id,max(customer_id) customer_id,city,order_ts,platform,app_version,payment_method,items_value_inr,delivery_fee_inr,discount_inr,status from raw_orders group by order_id) o join restaurants r using(restaurant_id) join calendar on calendar.city=r.city and calendar.date=date(order_ts);
create unique index oid on orders(order_id);
create index oc on orders(click_id);
create table impressions as select i.*,restaurant_id,city,cuisine,week from raw_ad_impressions i join campaigns using(campaign_id) join restaurants using(restaurant_id) join calendar using(city,date);
create table sessions as select s.*,week from raw_sessions s join calendar using(city,date);
create table ads as with a as (select click_id,count(*) conversions,sum(items_value_inr) revenue from orders where status='delivered' and click_id is not null group by 1)
select clicks.*,coalesce(conversions,0) conversions,coalesce(revenue,0) revenue from clicks left join a using(click_id);
create table weekly as select city,early,week,count(*) n,sum(items_value_inr) gmv from orders where status='delivered' group by city,week;
