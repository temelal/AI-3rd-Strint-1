from pathlib import Path

import pandas as pd


def load_tables(source="csv"):
    if source != "csv":
        raise ValueError("this submission uses local csv files")
    raw = Path(__file__).resolve().parents[1] / "data" / "raw"
    names = ["customers", "sellers", "products", "orders", "order_items", "payments", "reviews"]
    missing = [name + ".csv" for name in names if not (raw / (name + ".csv")).exists()]
    if missing:
        raise FileNotFoundError("copy the course csv files into data/raw: " + ", ".join(missing))
    return {name: pd.read_csv(raw / (name + ".csv")) for name in names}
