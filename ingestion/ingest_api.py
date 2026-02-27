import os

import requests
import pandas as pd
from sqlalchemy import create_engine, text


WAREHOUSE_DSN = os.getenv("WAREHOUSE_DSN", "postgresql://pipeline:pipeline@localhost:5432/warehouse")
API_SOURCE_URL = os.getenv("API_SOURCE_URL", "http://localhost:8081/orders")


def main() -> None:
    response = requests.get(API_SOURCE_URL, timeout=30)
    response.raise_for_status()

    orders = pd.DataFrame(response.json())
    orders["order_ts"] = pd.to_datetime(orders["order_ts"])
    engine = create_engine(WAREHOUSE_DSN)
    with engine.begin() as conn:
        conn.execute(text("truncate table raw.orders_api"))
    orders.to_sql("orders_api", engine, schema="raw", if_exists="append", index=False, method="multi")


if __name__ == "__main__":
    main()
