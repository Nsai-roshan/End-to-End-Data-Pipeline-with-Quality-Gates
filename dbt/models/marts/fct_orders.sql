select
    order_id,
    customer_id,
    product_id,
    quantity,
    order_total,
    order_status,
    order_ts
from {{ ref('int_orders_unified') }}
