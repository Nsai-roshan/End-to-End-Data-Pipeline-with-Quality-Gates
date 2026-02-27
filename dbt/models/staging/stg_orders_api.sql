select
    order_id,
    customer_id,
    product_id,
    quantity,
    order_total,
    order_status,
    order_ts,
    source_loaded_at
from {{ source('raw', 'orders_api') }}
