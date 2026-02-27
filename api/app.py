import os

from fastapi import FastAPI
from sqlalchemy import create_engine, text


WAREHOUSE_DSN = os.getenv("WAREHOUSE_DSN", "postgresql://pipeline:pipeline@localhost:5432/warehouse")
app = FastAPI(title="Analytics Serving API", version="1.0.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/customer-sales")
def customer_sales() -> list[dict]:
    engine = create_engine(WAREHOUSE_DSN)
    query = text(
        """
        select customer_id, customer_name, customer_segment, total_orders, total_revenue
        from marts.mart_customer_sales
        order by total_revenue desc
        """
    )
    with engine.begin() as conn:
        rows = conn.execute(query).mappings().all()
    return [dict(row) for row in rows]


@app.get("/product-sales")
def product_sales() -> list[dict]:
    engine = create_engine(WAREHOUSE_DSN)
    query = text(
        """
        select product_id, product_name, category, total_quantity, total_revenue
        from marts.mart_product_sales
        order by total_revenue desc
        """
    )
    with engine.begin() as conn:
        rows = conn.execute(query).mappings().all()
    return [dict(row) for row in rows]
