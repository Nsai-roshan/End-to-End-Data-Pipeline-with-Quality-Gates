select
    product_id,
    product_name,
    category,
    unit_price,
    updated_at,
    ingested_at
from {{ source('raw', 'products_file') }}
