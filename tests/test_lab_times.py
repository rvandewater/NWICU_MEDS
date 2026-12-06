"""Laboratory rows over the synthetic release of ``conftest.py``: the collection at ``charttime``, the
result at ``storetime``."""

from datetime import datetime

import polars as pl


def _family(events: pl.DataFrame, family: str) -> pl.DataFrame:
    return events.filter(pl.col("code").str.starts_with(f"LAB//{family}//"))


def test_the_collection_is_at_charttime(events: pl.DataFrame):
    """The collection carries the item and the priority (`UNK` if missing), and no value. A row
    without a `charttime` (subject 4, 0.9 mg/dL) has none."""
    collections = _family(events, "SPECIMEN_COLLECTED")
    c = "LAB//SPECIMEN_COLLECTED//"
    assert sorted(collections.select("subject_id", "time", "code").rows()) == [
        (1, datetime(2150, 1, 2, 6), f"{c}900001//ROUTINE"),
        (1, datetime(2150, 1, 2, 6), f"{c}900002//ROUTINE"),
        (2, datetime(2160, 3, 1, 10), f"{c}900001//STAT"),
        (3, datetime(2170, 6, 2, 6), f"{c}900003//UNK"),
        (4, datetime(2180, 9, 11, 7), f"{c}900001//ROUTINE"),
    ]
    for column in ("numeric_value", "text_value", "priority"):
        assert collections[column].null_count() == collections.height, column


def test_the_result_is_at_storetime(events: pl.DataFrame):
    """The result carries the value, the unit and the priority, at `storetime` whether that is
    after (subject 1, 900001), at (900002) or before (subject 2) `charttime`, and also where
    `charttime` is missing (subject 4, 0.9 mg/dL)."""
    # numeric_value is a float32: compare it rounded, as a float64.
    value = pl.col("numeric_value").cast(pl.Float64).round(4)
    results = _family(events, "RESULT").with_columns(value)
    columns = ["subject_id", "time", "code", "numeric_value", "text_value", "priority"]
    r = "LAB//RESULT//"
    expected = [
        (1, datetime(2150, 1, 2, 6), f"{r}900002//mEq/L", 140.0, None, "ROUTINE"),
        (1, datetime(2150, 1, 2, 7, 10), f"{r}900001//mg/dL", 1.1, None, "ROUTINE"),
        (2, datetime(2160, 3, 1, 9, 55), f"{r}900001//mg/dL", 2.4, None, "STAT"),
        (3, datetime(2170, 6, 2, 8), f"{r}900003//UNK", None, "Negative", None),
        (4, datetime(2180, 9, 11, 6, 30), f"{r}900001//mg/dL", 0.9, None, "ROUTINE"),
        (4, datetime(2180, 9, 11, 7, 45), f"{r}900001//mmol/L", 0.05, None, "ROUTINE"),
    ]
    got = results.select(columns).rows()
    assert sorted(got, key=str) == sorted(expected, key=str)
