"""Print a data-quality profile for the local Olist CSV files."""
from pathlib import Path
import json
from src.olist_loader import load_olist_data, validate_olist_data

if __name__ == "__main__":
    data = load_olist_data(Path("data/raw"))
    profile = validate_olist_data(data)
    print(json.dumps(profile, indent=2, default=str))
