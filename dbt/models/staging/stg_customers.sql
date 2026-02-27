select
    customer_id,
    trim(customer_name) as customer_name,
    lower(customer_email) as customer_email,
    customer_segment,
    created_at,
    ingested_at
from {{ source('raw', 'customers_file') }}
