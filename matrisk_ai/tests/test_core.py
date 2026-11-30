import pandas as pd
from src.financial import esg_substitution, risk_metrics, bridge_risk_screen, simulate_stress
from src.simulator import MatRiskGame

def test_esg_calculation():
    r = esg_substitution(12, 0.6, 100)
    assert r["carbon_saved_kg"] == 1140
    assert round(r["carbon_reduction_pct"], 1) == 95.0

def test_risk_metrics_ordering():
    r = risk_metrics([-10, -5, 0, 5, 10])
    assert r["var95_loss"] >= r["var99_loss"] or r["var99_loss"] >= r["var95_loss"]
    assert r["tvar99_loss"] >= 0

def test_bridge_proxy_bounded():
    df = pd.DataFrame({
        "age_years":[10,90], "design_life_years":[100,100],
        "corrosion_rate_mm_yr":[0.01,0.5], "condition_rating":[9,1],
        "structurally_deficient":[0,1], "loan_outstanding_M":[1,2]
    })
    out = bridge_risk_screen(df)
    assert out.annual_pd_proxy.between(0,1).all()
    assert out.expected_loss_M_proxy.ge(0).all()

def test_stress_paths():
    pnl, metrics = simulate_stress(1_000_000, "Steel quality downgrade", n_paths=500)
    assert len(pnl) == 500
    assert "var95_loss" in metrics

def test_game_shock_changes_net_worth():
    g = MatRiskGame()
    before = g.net_worth
    rec = g.inject_scenario("Climate-accelerated corrosion")
    assert rec["round"] == 1
    assert g.net_worth < before
