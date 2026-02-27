from pathlib import Path

import pandas as pd


def main() -> None:
    output_dir = Path("/opt/project/data")
    output_dir.mkdir(parents=True, exist_ok=True)

    products = pd.DataFrame(
        [
            {"product_id": 101, "product_name": "Noise Cancelling Headphones", "category": "audio", "unit_price": 19.99, "updated_at": "2025-01-01 08:00:00"},
            {"product_id": 102, "product_name": "Wireless Mouse", "category": "accessories", "unit_price": 15.99, "updated_at": "2025-01-01 08:30:00"},
            {"product_id": 103, "product_name": "Mechanical Keyboard", "category": "accessories", "unit_price": 24.99, "updated_at": "2025-01-01 09:00:00"},
            {"product_id": 104, "product_name": "USB-C Dock", "category": "peripherals", "unit_price": 89.99, "updated_at": "2025-01-01 09:30:00"},
        ]
    )
    products["updated_at"] = pd.to_datetime(products["updated_at"])
    products.to_parquet(output_dir / "products.parquet", index=False)


if __name__ == "__main__":
    main()
