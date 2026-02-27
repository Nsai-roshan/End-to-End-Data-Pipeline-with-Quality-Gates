import json
import os
from typing import Any

import pandas as pd
from kafka import KafkaConsumer
from sqlalchemy import create_engine, text


WAREHOUSE_DSN = os.getenv("WAREHOUSE_DSN", "postgresql://pipeline:pipeline@localhost:5432/warehouse")
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:29092")
CDC_TOPIC = os.getenv("CDC_TOPIC", "dbserver1.public.orders")


def normalize_event(payload: dict[str, Any]) -> dict[str, Any] | None:
    after = payload.get("after")
    op = payload.get("op")
    if not after:
        return None

    return {
        "order_id": after["order_id"],
        "customer_id": after["customer_id"],
        "product_id": after["product_id"],
        "quantity": after["quantity"],
        "order_total": after["order_total"],
        "order_status": after["order_status"],
        "op": op,
        "source_ts_ms": payload.get("ts_ms"),
        "source_loaded_at": pd.Timestamp.utcnow(),
    }


def upsert_rows(frame: pd.DataFrame) -> None:
    engine = create_engine(WAREHOUSE_DSN)
    with engine.begin() as conn:
        for row in frame.to_dict(orient="records"):
            conn.execute(
                text(
                    """
                    insert into raw.orders_cdc (
                        order_id, customer_id, product_id, quantity, order_total,
                        order_status, op, source_ts_ms, source_loaded_at
                    )
                    values (
                        :order_id, :customer_id, :product_id, :quantity, :order_total,
                        :order_status, :op, :source_ts_ms, :source_loaded_at
                    )
                    on conflict (order_id) do update set
                        customer_id = excluded.customer_id,
                        product_id = excluded.product_id,
                        quantity = excluded.quantity,
                        order_total = excluded.order_total,
                        order_status = excluded.order_status,
                        op = excluded.op,
                        source_ts_ms = excluded.source_ts_ms,
                        source_loaded_at = excluded.source_loaded_at
                    """
                ),
                row,
            )


def main() -> None:
    consumer = KafkaConsumer(
        CDC_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        consumer_timeout_ms=10000,
        value_deserializer=lambda m: json.loads(m.decode("utf-8")),
    )

    rows: list[dict[str, Any]] = []
    for message in consumer:
        payload = message.value.get("payload", {})
        row = normalize_event(payload)
        if row:
            rows.append(row)

    if rows:
        upsert_rows(pd.DataFrame(rows))


if __name__ == "__main__":
    main()
