-- postgresql equivalents of the local exploration queries
-- these are saved for neon; the notebook shows the executed sqlite queries

select count(*) as export_rows, count(distinct order_id) as orders
from laurier_raw.orders;

select order_status, count(*) as orders
from (select distinct * from laurier_raw.orders) o
group by order_status order by orders desc;

select date_trunc('month', order_purchase_ts)::date as month, count(*) as orders
from (select distinct * from laurier_raw.orders) o
group by 1 order by 1;

select lower(trim(category)) as category, count(*) as products
from laurier_raw.products group by 1 order by products desc;

select payment_type, count(*) as payment_rows, sum(payment_value) as payment_value
from laurier_raw.payments group by payment_type order by payment_value desc;

select review_score, count(*) as reviews
from laurier_raw.reviews group by review_score order by review_score;

-- fact-table value after the same cleaning decisions as the notebook
-- placeholder prices use product list_price, zero quantities leave the sample,
-- negative freight uses the valid category median, and lines aggregate before joins
with product_labels as (
    select product_id, list_price,
        case lower(trim(category))
            when 'electronique' then 'électronique'
            when 'maison et jardin' then 'maison & jardin'
            else lower(trim(category)) end as category
    from laurier_raw.products
), exact_lines as (
    select distinct * from laurier_raw.order_items
), ranked_lines as (
    select *, row_number() over (
        partition by order_id, item_seq
        order by case when unit_price >= 99999 then 1 else 0 end
    ) as preferred_copy
    from exact_lines
), lines as (
    select * from ranked_lines where preferred_copy = 1
), valid_lines as (
    select i.*, p.category, p.list_price
    from lines i join product_labels p using (product_id)
    where i.quantity > 0
), freight_medians as (
    select category, percentile_cont(0.5) within group (order by freight_value) as median_freight
    from valid_lines where freight_value >= 0 group by category
), order_values as (
    select i.order_id,
        sum((case when i.unit_price >= 99999 then i.list_price else i.unit_price end) * i.quantity)
            as items_value,
        sum(case when i.freight_value < 0 then m.median_freight else i.freight_value end) as freight
    from valid_lines i join freight_medians m using (category) group by i.order_id
), orders as (
    select distinct * from laurier_raw.orders
)
select o.order_id, v.items_value, v.freight, v.items_value + v.freight as order_value
from orders o left join order_values v using (order_id);
