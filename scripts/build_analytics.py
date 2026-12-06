"""Build cleaned Olist outputs and an order-level analytics mart."""
from pathlib import Path
import json

from src.olist_loader import load_olist_data
from src.olist_transform import build_analytics_tables, save_analytics_tables


if __name__ == "__main__":
    source_tables = load_olist_data(Path("data/raw"))
    analytics_tables = build_analytics_tables(source_tables)
    row_counts = save_analytics_tables(analytics_tables, Path("data/processed"))
    print("Processed tables created successfully:")
    print(json.dumps(row_counts, indent=2))
