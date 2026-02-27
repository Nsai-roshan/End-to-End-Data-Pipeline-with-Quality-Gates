from fastapi import FastAPI


app = FastAPI(title="Mock Source API")


@app.get("/orders")
def orders() -> list[dict]:
    return [
        {"order_id": 7001, "customer_id": 1, "product_id": 101, "quantity": 1, "order_total": 19.99, "order_status": "placed", "order_ts": "2025-01-02T10:00:00"},
        {"order_id": 7002, "customer_id": 2, "product_id": 102, "quantity": 3, "order_total": 47.97, "order_status": "shipped", "order_ts": "2025-01-02T11:15:00"},
        {"order_id": 7003, "customer_id": 4, "product_id": 104, "quantity": 1, "order_total": 89.99, "order_status": "placed", "order_ts": "2025-01-02T12:30:00"},
    ]
