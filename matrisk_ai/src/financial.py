import numpy as np
import pandas as pd

TECH_FEATURES = [
    "daily_return", "return_5d", "return_21d", "volatility_21d_ann",
    "sma_21", "sma_63", "bollinger_z", "rsi_14", "macd",
    "momentum_10d", "momentum_21d", "term_spread"
]

def add_material_signal(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["mqi_signal"] = (out["mqi"] - 50.0) / 50.0
    out["disruption_signal"] = out["supply_disruption_prob"].clip(0, 1)
    out["cross_domain_signal"] = (
        0.6 * out["mqi_signal"].fillna(0)
        - 0.4 * out["disruption_signal"].fillna(0)
    )
    return out

def commodity_baseline(df: pd.DataFrame, horizon=21) -> pd.DataFrame:
    """Transparent signal baseline; not a trained forecasting model."""
    out = add_material_signal(df).sort_values(["commodity", "date"]).copy()
    out["future_return"] = out.groupby("commodity")["close"].shift(-horizon) / out["close"] - 1
    out["baseline_score"] = (
        0.35 * out["momentum_21d"].fillna(0)
        + 0.25 * out["mqi_21d_trend"].fillna(0) / 100
        - 0.25 * out["supply_disruption_prob"].fillna(0)
        + 0.15 * out["green_premium_per_kg"].fillna(0)
    )
    return out

def bridge_risk_screen(df: pd.DataFrame) -> pd.DataFrame:
    """Explainable screening proxy. Replace with validated survival model."""
    out = df.copy()
    age = (out["age_years"].fillna(0) / out["design_life_years"].replace(0, np.nan)).fillna(0).clip(0, 2)
    corrosion = out["corrosion_rate_mm_yr"].fillna(0).clip(0, 1)
    condition = (10 - out["condition_rating"].fillna(5)).clip(0, 9) / 9
    # Monotonic screening score, mapped to a bounded illustrative annual PD.
    risk_score = 0.40 * age.clip(0, 1) + 0.35 * condition + 0.25 * (corrosion / 0.2).clip(0, 1)
    out["screening_risk_score"] = risk_score.clip(0, 1)
    out["annual_pd_proxy"] = (0.005 + 0.20 * out["screening_risk_score"]).clip(0.005, 0.205)
    out["lgd_proxy"] = np.where(out.get("structurally_deficient", 0) == 1, 0.65, 0.40)
    out["ead_M"] = out["loan_outstanding_M"].fillna(0)
    out["expected_loss_M_proxy"] = out["annual_pd_proxy"] * out["lgd_proxy"] * out["ead_M"]
    return out

def esg_substitution(original_intensity, substitute_intensity, quantity_kg,
                     original_cost_per_kg=0.0, substitute_cost_per_kg=0.0):
    carbon_saved = (original_intensity - substitute_intensity) * quantity_kg
    cost_delta = (substitute_cost_per_kg - original_cost_per_kg) * quantity_kg
    return {
        "carbon_saved_kg": float(carbon_saved),
        "carbon_reduction_pct": float(100 * (original_intensity - substitute_intensity) / original_intensity) if original_intensity else 0.0,
        "cost_delta": float(cost_delta),
    }

def risk_metrics(pnl):
    pnl = np.asarray(pnl, dtype=float)
    losses = -pnl
    var95 = float(np.quantile(losses, 0.95))
    var99 = float(np.quantile(losses, 0.99))
    tail = losses[losses >= var99]
    return {
        "expected_pnl": float(np.mean(pnl)),
        "var95_loss": var95,
        "var99_loss": var99,
        "tvar99_loss": float(np.mean(tail)) if len(tail) else var99,
        "worst_loss": float(np.max(losses)),
    }

def simulate_stress(portfolio_value, scenario, n_paths=10000, seed=7):
    """Illustrative scenario shocks; parameters are explicit assumptions."""
    params = {
        "Rare earth supply crisis": (-0.12, 0.025),
        "Steel quality downgrade": (-0.08, 0.020),
        "Climate-accelerated corrosion": (-0.06, 0.018),
        "Recycled material mandate": (-0.025, 0.015),
        "Novel alloy substitution": (-0.045, 0.022),
    }
    if scenario not in params:
        raise ValueError(f"Unknown scenario: {scenario}")
    mean_return, sigma = params[scenario]
    rng = np.random.default_rng(seed)
    pnl = portfolio_value * rng.normal(mean_return, sigma, n_paths)
    return pnl, risk_metrics(pnl)
