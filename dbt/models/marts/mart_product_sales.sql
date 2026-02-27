select
    p.product_id,
    p.product_name,
    p.category,
    count(f.order_id) as total_orders,
    coalesce(sum(f.quantity), 0) as total_quantity,
    coalesce(sum(f.order_total), 0) as total_revenue
from {{ ref('dim_products') }} p
left join {{ ref('fct_orders') }} f
    on p.product_id = f.product_id
group by 1, 2, 3
