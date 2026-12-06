"""Run business-key and relationship checks on the Olist source data."""
from pathlib import Path
import json

from src.olist_audit import audit_olist_data
from src.olist_loader import load_olist_data


if __name__ == "__main__":
    tables = load_olist_data(Path("data/raw"))
    print(json.dumps(audit_olist_data(tables), indent=2, default=str))
