import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text


WAREHOUSE_DSN = os.getenv("WAREHOUSE_DSN", "postgresql://pipeline:pipeline@localhost:5432/warehouse")
DATA_DIR = Path(os.getenv("DATA_DIR", "/opt/project/data"))


def load_table(frame: pd.DataFrame, table_name: str) -> None:
    engine = create_engine(WAREHOUSE_DSN)
    with engine.begin() as conn:
        conn.execute(text(f"truncate table raw.{table_name}"))
    frame["ingested_at"] = pd.Timestamp.utcnow()
    frame.to_sql(table_name, engine, schema="raw", if_exists="append", index=False, method="multi")


def main() -> None:
    customers = pd.read_csv(DATA_DIR / "customers.csv", parse_dates=["created_at"])
    load_table(customers, "customers_file")

    products = pd.read_parquet(DATA_DIR / "products.parquet")
    load_table(products, "products_file")


if __name__ == "__main__":
    main()
