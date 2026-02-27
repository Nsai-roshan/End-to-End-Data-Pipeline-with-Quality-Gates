select
    customer_id,
    count(*) as total_orders,
    sum(order_total) as total_revenue,
    avg(order_total) as average_order_value,
    max(order_ts) as last_order_ts
from {{ ref('int_orders_unified') }}
group by 1
