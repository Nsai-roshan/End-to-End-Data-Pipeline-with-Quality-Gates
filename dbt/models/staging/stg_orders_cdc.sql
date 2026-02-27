select
    order_id,
    customer_id,
    product_id,
    quantity,
    order_total,
    order_status,
    to_timestamp(source_ts_ms / 1000.0) as order_ts,
    source_loaded_at
from {{ source('raw', 'orders_cdc') }}
where op in ('c', 'r', 'u')
