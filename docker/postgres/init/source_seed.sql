create table if not exists public.orders (
    order_id integer primary key,
    customer_id integer not null,
    product_id integer not null,
    quantity integer not null,
    order_total numeric(10,2) not null,
    order_status text not null default 'placed',
    updated_at timestamp not null default current_timestamp
);

insert into public.orders (order_id, customer_id, product_id, quantity, order_total, order_status, updated_at)
values
    (9001, 1, 101, 2, 39.98, 'placed', current_timestamp - interval '1 day'),
    (9002, 2, 102, 1, 15.99, 'shipped', current_timestamp - interval '12 hours'),
    (9003, 3, 103, 5, 124.95, 'placed', current_timestamp - interval '2 hours')
on conflict (order_id) do nothing;
