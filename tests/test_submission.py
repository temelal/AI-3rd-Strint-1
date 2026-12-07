import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def test_order_grain_and_missing_delivery():
    f = pd.read_parquet(ROOT / "data/processed/order_fact.parquet")
    raw = pd.read_csv(ROOT / "data/raw/orders.csv").drop_duplicates()
    assert len(f) == len(raw)
    assert f.order_id.is_unique
    assert f.loc[f.delivered_ts.isna(), "is_late"].isna().all()
    known = f.delivered_ts.notna()
    expected = f.loc[known, "delivered_ts"].dt.normalize() > f.loc[known, "estimated_delivery_date"]
    assert np.array_equal(f.loc[known, "is_late"].astype(bool), expected)


def test_sales_and_value_reconciliation():
    f = pd.read_parquet(ROOT / "data/processed/order_fact.parquet")
    expected = ~f.order_status.isin(["canceled", "unavailable"])
    assert np.array_equal(f.is_sale, expected)
    s = f.loc[f.is_sale & f.value_valid]
    assert (s.order_value > 0).all()
    assert np.allclose(s.order_value, s.items_value + s.freight)
    result = json.loads((ROOT / "docs/tables/analysis_results.json").read_text())
    assert np.isclose(result["kpi"]["gmv"], s.order_value.sum())
    category = pd.read_csv(ROOT / "docs/tables/q9_categories.csv")
    assert np.isclose(category.gmv.sum(), s.order_value.sum())


def test_conflicting_line_is_recovered_once():
    raw = pd.read_csv(ROOT / "data/raw/order_items.csv").drop_duplicates()
    conflicts = raw.loc[raw.duplicated(["order_id", "item_seq"], keep=False)]
    f = pd.read_parquet(ROOT / "data/processed/order_fact.parquet").set_index("order_id")
    assert len(conflicts) > 0
    for order_id, group in conflicts.groupby("order_id"):
        valid = group.loc[group.unit_price.lt(99999)]
        assert len(valid) == 1
        valid_lines = raw.loc[raw.order_id.eq(order_id) & raw.unit_price.lt(99999)]
        assert valid_lines.item_seq.is_unique
        assert valid_lines.quantity.gt(0).all() and valid_lines.freight_value.ge(0).all()
        expected = float((valid_lines.unit_price * valid_lines.quantity + valid_lines.freight_value).sum())
        assert np.isclose(f.loc[order_id, "order_value"], expected)


def test_notebook_is_executed_and_has_twenty_answers():
    notebook = json.loads((ROOT / "notebooks/eda_place_laurier.ipynb").read_text())
    code = [c for c in notebook["cells"] if c["cell_type"] == "code"]
    assert [c["execution_count"] for c in code] == list(range(1, len(code) + 1))
    assert not any(o["output_type"] == "error" for c in code for o in c["outputs"])
    headings = ["".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "markdown"]
    assert sum(bool(re.match(r"### q\d+\.", h)) for h in headings) == 20
    answers = [o for c in code for o in c["outputs"] if "answer for the board" in str(o)]
    assert len(answers) == 20
    assert len(list((ROOT / "docs/figures").glob("q[0-9][0-9].png"))) == 20


def test_summary_is_one_page_without_document_metadata():
    reader = PdfReader(ROOT / "docs/executive_summary.pdf")
    assert len(reader.pages) == 1
    assert not reader.metadata
    text = reader.pages[0].extract_text()
    assert "6414016" in text
    assert "chiffres clés" in text
    assert text == text.lower()


def test_aggregate_tables_do_not_expose_customer_rows():
    for path in (ROOT / "docs/tables").glob("*.csv"):
        cols = pd.read_csv(path, nrows=0).columns
        assert not set(cols) & {"customer_id", "postal_fsa", "review_comment", "order_id"}
