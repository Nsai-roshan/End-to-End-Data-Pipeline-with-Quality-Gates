select
    c.customer_id,
    c.customer_name,
    c.customer_segment,
    coalesce(m.total_orders, 0) as total_orders,
    coalesce(m.total_revenue, 0) as total_revenue,
    m.average_order_value,
    m.last_order_ts
from {{ ref('dim_customers') }} c
left join {{ ref('int_customer_order_metrics') }} m
    on c.customer_id = m.customer_id
