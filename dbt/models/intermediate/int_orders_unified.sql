with api_orders as (
    select * from {{ ref('stg_orders_api') }}
),
cdc_orders as (
    select * from {{ ref('stg_orders_cdc') }}
),
unioned as (
    select * from api_orders
    union all
    select * from cdc_orders
),
deduped as (
    select
        *,
        row_number() over (partition by order_id order by source_loaded_at desc) as row_num
    from unioned
)
select
    order_id,
    customer_id,
    product_id,
    quantity,
    order_total,
    order_status,
    order_ts,
    source_loaded_at
from deduped
where row_num = 1
