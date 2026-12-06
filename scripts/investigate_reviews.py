"""Investigate repeated review IDs without deleting or modifying source data."""
from pathlib import Path
import pandas as pd


if __name__ == "__main__":
    path = Path("data/raw/olist_order_reviews_dataset.csv")
    reviews = pd.read_csv(path)

    duplicate_mask = reviews.duplicated(subset=["review_id"], keep=False)
    duplicates = reviews.loc[duplicate_mask].sort_values(
        ["review_id", "order_id"]
    )

    print(f"Total review rows: {len(reviews):,}")
    print(f"Unique review IDs: {reviews['review_id'].nunique():,}")
    print(f"Rows belonging to repeated review IDs: {int(duplicate_mask.sum()):,}")
    print(f"Repeated review ID groups: {int(reviews['review_id'].duplicated().sum()):,}")
    print("\nRepeated review ID group sizes:")
    print(
        reviews.loc[duplicate_mask]
        .groupby("review_id")
        .size()
        .value_counts()
        .sort_index()
        .rename_axis("rows_per_review_id")
        .rename("number_of_groups")
        .to_string()
    )

    print("\nAre repeated review IDs linked to multiple orders?")
    print(
        duplicates.groupby("review_id")["order_id"].nunique()
        .value_counts()
        .sort_index()
        .rename_axis("distinct_orders_per_review_id")
        .rename("number_of_review_ids")
        .to_string()
    )

    print("\nSample repeated records (identifiers and scores only):")
    columns = ["review_id", "order_id", "review_score", "review_creation_date"]
    print(duplicates[columns].head(20).to_string(index=False))
