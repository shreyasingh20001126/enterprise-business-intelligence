"""Load and validate the Olist CSV files from a local directory."""
from pathlib import Path
import pandas as pd

REQUIRED_FILES = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "products": "olist_products_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
}

def load_olist_data(data_dir: str | Path) -> dict[str, pd.DataFrame]:
    root = Path(data_dir)
    missing = [filename for filename in REQUIRED_FILES.values() if not (root / filename).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing Olist CSV files: " + ", ".join(missing) +
            ". Download and extract the dataset into data/raw/."
        )
    return {
        key: pd.read_csv(root / filename, low_memory=False)
        for key, filename in REQUIRED_FILES.items()
    }

def validate_olist_data(tables: dict[str, pd.DataFrame]) -> dict[str, dict]:
    """Return row counts, duplicate counts and missing-value counts per table."""
    from src.data_validation import profile_dataframe
    return {name: profile_dataframe(frame) for name, frame in tables.items()}
