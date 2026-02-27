select
    customer_id,
    customer_name,
    customer_email,
    customer_segment,
    created_at
from {{ ref('stg_customers') }}
