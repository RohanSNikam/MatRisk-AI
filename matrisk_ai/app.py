from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
from src.data import load_commodity, load_bridges, load_failures, DEFAULT_DATA, validate_commodity_merge
from src.financial import commodity_baseline, bridge_risk_screen, simulate_stress, esg_substitution
from src.simulator import MatRiskGame, SCENARIOS

st.set_page_config(page_title="MatRisk AI & Lab", page_icon="🧪", layout="wide")
st.title("🧪 MatRisk AI | MatRisk Lab")
st.caption("Material intelligence × financial risk analytics — research prototype")

@st.cache_data
def get_data():
    c = load_commodity()
    b = load_bridges()
    f = load_failures()
    validate_commodity_merge(c)
    return c, b, f

try:
    commodity, bridges, failures = get_data()
    data_ok = True
except Exception as exc:
    data_ok = False
    st.error(f"Data loading issue: {exc}")
    st.info("Place the supplied CSV files in data/raw/ as described in README.md.")

section = st.sidebar.radio("Workspace", [
    "Commodity Intelligence", "Infrastructure Risk", "Stress Testing",
    "ESG Substitution", "MatRisk Lab"
])

if data_ok and section == "Commodity Intelligence":
    st.header("Commodity signals with material intelligence")
    c = commodity_baseline(commodity)
    names = sorted(c["commodity"].dropna().unique())
    selected = st.selectbox("Commodity", names)
    d = c[c.commodity == selected].dropna(subset=["date"]).sort_values("date")
    a, b, cc = st.columns(3)
    latest = d.iloc[-1]
    a.metric("Latest close", f"{latest.close:,.2f}")
    b.metric("Material Quality Index", f"{latest.mqi:.1f}")
    cc.metric("Supply disruption probability", f"{latest.supply_disruption_prob:.1%}")
    fig = px.line(d, x="date", y="close", title=f"{selected}: historical close")
    st.plotly_chart(fig, use_container_width=True)
    fig2 = px.line(d, x="date", y=["mqi", "mqi_21d_trend"], title="Material Quality Index and trend")
    st.plotly_chart(fig2, use_container_width=True)
    st.metric("Latest research signal score", f"{latest.baseline_score:.4f}")
    st.caption("Signal score is a transparent heuristic, not a validated price forecast or trading recommendation.")

elif data_ok and section == "Infrastructure Risk":
    st.header("Infrastructure asset risk screening")
    r = bridge_risk_screen(bridges)
    ids = st.multiselect("Select bridges", r.bridge_id.tolist(), default=r.bridge_id.head(10).tolist())
    view = r[r.bridge_id.isin(ids)]
    x, y, z = st.columns(3)
    x.metric("Selected assets", f"{len(view):,}")
    y.metric("Proxy expected loss", f"${view.expected_loss_M_proxy.sum():,.3f}M")
    z.metric("Average screening score", f"{view.screening_risk_score.mean():.1%}" if len(view) else "—")
    st.dataframe(view[["bridge_id","material","age_years","condition_rating","corrosion_rate_mm_yr","annual_pd_proxy","lgd_proxy","ead_M","expected_loss_M_proxy"]], use_container_width=True)
    st.plotly_chart(px.histogram(r, x="annual_pd_proxy", nbins=30, title="Distribution of illustrative annual PD proxy"), use_container_width=True)
    st.warning("Screening proxy only. It is not a calibrated survival model or engineering safety assessment.")

elif data_ok and section == "Stress Testing":
    st.header("Material-financial Monte Carlo stress testing")
    scenario = st.selectbox("Shock scenario", list(SCENARIOS))
    portfolio = st.number_input("Portfolio value (USD)", min_value=10000.0, value=5_000_000.0, step=100000.0)
    n = st.select_slider("Simulation paths", options=[1000, 5000, 10000, 20000], value=10000)
    if st.button("Run stress test", type="primary"):
        pnl, metrics = simulate_stress(portfolio, scenario, n)
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Expected P&L", f"${metrics['expected_pnl']:,.0f}")
        m2.metric("VaR 95% loss", f"${metrics['var95_loss']:,.0f}")
        m3.metric("VaR 99% loss", f"${metrics['var99_loss']:,.0f}")
        m4.metric("TVaR 99% loss", f"${metrics['tvar99_loss']:,.0f}")
        st.plotly_chart(px.histogram(x=pnl, nbins=60, title="Simulated portfolio P&L"), use_container_width=True)
        st.caption(SCENARIOS[scenario]["description"])

elif data_ok and section == "ESG Substitution":
    st.header("Material substitution impact analyser")
    col1, col2 = st.columns(2)
    with col1:
        original = st.number_input("Original carbon intensity (kg CO₂e/kg)", min_value=0.001, value=12.0)
        old_cost = st.number_input("Original cost (USD/kg)", min_value=0.0, value=2.5)
    with col2:
        substitute = st.number_input("Substitute carbon intensity (kg CO₂e/kg)", min_value=0.0, value=0.6)
        new_cost = st.number_input("Substitute cost (USD/kg)", min_value=0.0, value=2.8)
    qty = st.number_input("Material quantity (kg)", min_value=1.0, value=10000.0, step=1000.0)
    result = esg_substitution(original, substitute, qty, old_cost, new_cost)
    a,b,c = st.columns(3)
    a.metric("Carbon saved", f"{result['carbon_saved_kg']:,.0f} kg CO₂e")
    b.metric("Carbon reduction", f"{result['carbon_reduction_pct']:.1f}%")
    c.metric("Cost change", f"${result['cost_delta']:,.2f}")
    st.caption("Illustrative calculator. Use verified lifecycle-assessment factors and comparable material performance before making ESG claims.")

elif section == "MatRisk Lab":
    st.header("MatRisk Lab — Campaign prototype")
    if "game" not in st.session_state:
        st.session_state.game = MatRiskGame()
    game = st.session_state.game
    a,b,c,d = st.columns(4)
    a.metric("Net worth", f"${game.net_worth:,.0f}")
    b.metric("Cash", f"${game.cash:,.0f}")
    c.metric("Score", f"{game.score}/120")
    d.metric("Round", game.round_no)
    st.subheader("Choose your portfolio action")
    action = st.selectbox("Action", ["hold","buy_commodity","sell_commodity","inspect_asset","reinforce_asset"])
    amount = st.number_input("Amount (USD; used for buy/sell/reinforce)", min_value=0.0, value=25000.0, step=5000.0)
    if st.button("Apply action"):
        game.apply_action(action, amount)
        st.success("Action applied.")
    scenario = st.selectbox("Inject material shock", list(SCENARIOS))
    st.info(SCENARIOS[scenario]["description"])
    if st.button("Advance round / inject shock", type="primary"):
        record = game.inject_scenario(scenario)
        st.write(record)
        st.write("AI opponent recommendation:", game.ai_opponent_action())
    if game.history:
        st.dataframe(pd.DataFrame(game.history), use_container_width=True)
        st.plotly_chart(px.line(pd.DataFrame(game.history), x="round", y="net_worth", title="Campaign net worth"), use_container_width=True)
    if st.button("Reset campaign"):
        st.session_state.game = MatRiskGame()
        st.rerun()
