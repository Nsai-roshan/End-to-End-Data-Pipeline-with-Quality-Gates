import argparse
import os
from dataclasses import dataclass

import pandas as pd
from sqlalchemy import create_engine


WAREHOUSE_DSN = os.getenv("WAREHOUSE_DSN", "postgresql://pipeline:pipeline@localhost:5432/warehouse")


@dataclass
class ValidationResult:
    name: str
    passed: bool
    detail: str


def read_query(query: str) -> pd.DataFrame:
    engine = create_engine(WAREHOUSE_DSN)
    return pd.read_sql(query, engine)


def validate_raw_schema() -> ValidationResult:
    query = """
        select column_name
        from information_schema.columns
        where table_schema = 'raw' and table_name = 'orders_api'
        order by ordinal_position
    """
    columns = set(read_query(query)["column_name"].tolist())
    expected = {"order_id", "customer_id", "product_id", "quantity", "order_total", "order_status", "order_ts", "source_loaded_at"}
    missing = sorted(expected - columns)
    return ValidationResult("raw_schema", not missing, f"missing={missing}" if missing else "ok")


def validate_freshness() -> ValidationResult:
    query = "select max(source_loaded_at) as max_loaded_at from raw.orders_api"
    result = read_query(query)
    max_loaded_at = pd.to_datetime(result.iloc[0]["max_loaded_at"])
    if pd.isna(max_loaded_at):
        return ValidationResult("freshness", False, "no rows found in raw.orders_api")
    age_minutes = (pd.Timestamp.utcnow(tz=max_loaded_at.tz) - max_loaded_at).total_seconds() / 60
    passed = age_minutes <= 120
    return ValidationResult("freshness", passed, f"age_minutes={age_minutes:.2f}")


def validate_referential_integrity() -> ValidationResult:
    query = """
        select count(*) as invalid_rows
        from marts.fct_orders f
        left join marts.dim_customers c on f.customer_id = c.customer_id
        left join marts.dim_products p on f.product_id = p.product_id
        where c.customer_id is null or p.product_id is null
    """
    invalid_rows = int(read_query(query).iloc[0]["invalid_rows"])
    return ValidationResult("referential_integrity", invalid_rows == 0, f"invalid_rows={invalid_rows}")


def validate_anomaly() -> ValidationResult:
    query = """
        with daily_sales as (
            select date(order_ts) as order_date, sum(order_total) as revenue
            from marts.fct_orders
            group by 1
        )
        select
            order_date,
            revenue,
            avg(revenue) over () as mean_revenue,
            stddev_pop(revenue) over () as std_revenue
        from daily_sales
        order by order_date desc
        limit 1
    """
    row = read_query(query).iloc[0]
    std_revenue = float(row["std_revenue"] or 0)
    if std_revenue == 0:
        return ValidationResult("anomaly", True, "insufficient variance")
    z_score = abs((float(row["revenue"]) - float(row["mean_revenue"])) / std_revenue)
    return ValidationResult("anomaly", z_score < 3, f"z_score={z_score:.2f}")


def run(check: str) -> list[ValidationResult]:
    if check == "raw":
        return [validate_raw_schema(), validate_freshness()]
    if check == "marts":
        return [validate_referential_integrity(), validate_anomaly()]
    raise ValueError(f"unsupported check group: {check}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", required=True, choices=["raw", "marts"])
    args = parser.parse_args()

    results = run(args.check)
    failed = [result for result in results if not result.passed]

    for result in results:
        print(f"{result.name}: {'PASS' if result.passed else 'FAIL'} - {result.detail}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
