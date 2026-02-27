create schema if not exists raw;
create schema if not exists staging;
create schema if not exists intermediate;
create schema if not exists marts;

create table if not exists raw.customers_file (
    customer_id integer primary key,
    customer_name text not null,
    customer_email text not null,
    customer_segment text not null,
    created_at timestamp not null,
    ingested_at timestamp not null default current_timestamp
);

create table if not exists raw.products_file (
    product_id integer primary key,
    product_name text not null,
    category text not null,
    unit_price numeric(10,2) not null,
    updated_at timestamp not null,
    ingested_at timestamp not null default current_timestamp
);

create table if not exists raw.orders_api (
    order_id integer primary key,
    customer_id integer not null,
    product_id integer not null,
    quantity integer not null,
    order_total numeric(10,2) not null,
    order_status text not null,
    order_ts timestamp not null,
    source_loaded_at timestamp not null default current_timestamp
);

create table if not exists raw.orders_cdc (
    order_id integer primary key,
    customer_id integer not null,
    product_id integer not null,
    quantity integer not null,
    order_total numeric(10,2) not null,
    order_status text not null,
    op text not null,
    source_ts_ms bigint,
    source_loaded_at timestamp not null default current_timestamp
);
