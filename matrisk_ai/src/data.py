from pathlib import Path
import pandas as pd

DEFAULT_DATA = Path(__file__).resolve().parents[1] / "data" / "raw"

def load_csv(filename: str, data_dir=DEFAULT_DATA) -> pd.DataFrame:
    path = Path(data_dir) / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Put the supplied dataset in data/raw/.")
    return pd.read_csv(path)

def load_commodity(data_dir=DEFAULT_DATA):
    prices = load_csv("DS2_commodity_prices_10yr.csv", data_dir)
    cross = load_csv("DS4_crossdomain_features_daily.csv", data_dir)
    prices["date"] = pd.to_datetime(prices["date"])
    cross["date"] = pd.to_datetime(cross["date"])
    merged = prices.merge(cross, on=["date", "commodity"], how="left", validate="one_to_one")
    return merged.sort_values(["commodity", "date"]).reset_index(drop=True)

def load_bridges(data_dir=DEFAULT_DATA):
    df = load_csv("DS3_infrastructure_bridges_5000.csv", data_dir)
    for c in ["age_years", "corrosion_rate_mm_yr", "condition_rating",
              "loan_outstanding_M", "replacement_cost_M"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df

def load_failures(data_dir=DEFAULT_DATA):
    return load_csv("DS6_historical_failures_2000.csv", data_dir)

def validate_commodity_merge(df):
    required = {"date", "commodity", "close", "mqi", "supply_disruption_prob"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Commodity data missing columns: {sorted(missing)}")
    if df.duplicated(["date", "commodity"]).any():
        raise ValueError("Duplicate date/commodity keys detected.")
    return True
