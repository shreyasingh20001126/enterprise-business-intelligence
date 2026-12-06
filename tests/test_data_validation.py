import pandas as pd
import pytest
from src.data_validation import profile_dataframe, require_columns


def test_profile_dataframe_counts_duplicates_and_missing_values():
    frame = pd.DataFrame(
        {
            "order_id": [1, 1, 2],
            "amount": [10.0, 10.0, None],
        }
    )
    result = profile_dataframe(frame)
    assert result["rows"] == 3
    assert result["duplicate_rows"] == 1
    assert result["missing_by_column"]["amount"] == 1


def test_require_columns_raises_for_missing_column():
    with pytest.raises(ValueError, match="Missing required columns"):
        require_columns(pd.DataFrame({"id": [1]}), {"id", "amount"})
