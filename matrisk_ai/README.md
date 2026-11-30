# MatRisk AI & MatRisk Lab

A dual-domain prototype connecting material-science signals with commodity, infrastructure, insurance and ESG analytics, plus a gamified portfolio simulator.

## What is implemented
- Data loaders for the supplied DS-2, DS-3, DS-4, DS-5 and DS-6 CSV files.
- Data validation and DS-2/DS-4 merge on `date, commodity`.
- Commodity signal baseline using technical features and Material Quality Index (MQI).
- Bridge condition screening and transparent PD/LGD/EAD/Expected Loss calculations.
- Monte Carlo portfolio stress testing for five material-financial shocks.
- ESG material substitution calculator.
- MatRisk Lab campaign prototype with asset and commodity positions, event shocks, score and AI opponent.
- Streamlit dashboard with five analytics/simulation sections.
- Unit tests for core calculations.

## Important scope and scientific limitations
This is a working baseline/prototype, not a completed research-grade CGNN/PINN/DeepSurv/WGAN-GP system. The supplied files include a small sample material-properties sheet in `MatRisk_AI_Sample_Datasets.xlsx`, but the documented full DS-1 material properties CSV (5,500 rows) and crystal structures are not present in the supplied CSV set. Crystal graph learning therefore cannot honestly be trained from the supplied files alone.

The current bridge PD is a transparent screening proxy based on condition, age and corrosion; it is **not** a calibrated survival model. Commodity signals are research baselines, not investment advice or validated trading alpha. Stress scenarios are illustrative assumptions. Replace these with trained, calibrated models and out-of-time validation before operational use.

## Setup
Python 3.11+ recommended.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

Copy the supplied CSV files into `data/raw/`:
- `DS2_commodity_prices_10yr.csv`
- `DS3_infrastructure_bridges_5000.csv`
- `DS4_crossdomain_features_daily.csv`
- `DS5_element_prices_monthly.csv`
- `DS6_historical_failures_2000.csv`

Do not commit private/raw datasets to a public repository. Use DVC or private storage for data versioning.

Run:
```bash
streamlit run app.py
```

Run tests:
```bash
pytest -q
```

## Dashboard sections
1. Commodity intelligence
2. Infrastructure risk
3. Stress testing
4. ESG substitution
5. MatRisk Lab simulator

## Architecture
```mermaid
flowchart TD
  A[Material / Commodity / Bridge / Failure Data] --> B[Validation & Feature Engineering]
  B --> C[Material Intelligence]
  B --> D[Financial Intelligence]
  C --> E[Cross-Domain Risk Engine]
  D --> E
  E --> F[Risk Dashboard]
  E --> G[MatRisk Lab Simulator]
```

## Recommended next research milestones
1. Acquire DS-1 (5,500-row material-property file) and crystal structure records from Materials Project/AFLOW; preserve source IDs and provenance.
2. Add Matminer descriptors and crystal graphs with pymatgen + PyTorch Geometric.
3. Train CGNN and compare against tabular baselines using material-level splits.
4. Add PINN penalties for elastic-moduli consistency, Poisson bounds, positive moduli/density and formation-energy stability labels.
5. Add walk-forward commodity backtesting with transaction costs and leakage-safe feature timing.
6. Replace bridge screening proxy with a censoring-aware survival model and temporal/geographic holdouts.
7. Calibrate insurance frequency/severity and validate tail estimates.
8. Build inverse-design GAN only after a validated property predictor and composition-cost dataset exist.

## Dataset notes
The dataset README specifies DS-2 + DS-4 merge on `(date, commodity)`, DS-3 for RUL/credit-risk modelling, DS-5 for element cost constraints, and DS-6 for failure validation/insurance calibration. The current app uses only columns that exist in the supplied files.
