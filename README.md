# Ethiopia Financial Inclusion Forecasting System

Scenario forecasts of financial inclusion in Ethiopia for 2025–2027, covering **access** (account ownership) and **usage** (digital payment adoption). The project combines Global Findex, NBE, EthSwitch and operator data with a documented set of national events (Telebirr, Safaricom/M-Pesa, Fayda Digital ID, FX reform, EthioPay) to produce Pessimistic, Base and Optimistic projections, and serves them in a Streamlit dashboard.

The central finding is the "Missing Millions" paradox: roughly 65 million mobile-money accounts were opened between 2021 and 2024, yet Findex account ownership rose only 3 percentage points (46% → 49%). Access has hit an infrastructure ceiling while usage among the already-included accelerates.

## Project structure

```text
.
├── dashboard/
│   ├── app.py                 Streamlit dashboard (Overview, Trends, Forecasts, Targets, Model)
│   └── theme.py               Monochrome developer UI: CSS, HTML components, Altair styling
├── data/
│   ├── raw/                   Source workbooks and CSVs, reference codes, schema notes
│   └── processed/             Enriched dataset, impact links, forecasts.csv
├── models/
│   └── impact_matrix.csv      Event → indicator impacts, derived from impact_links.csv
├── notebooks/
│   ├── 02_eda.ipynb           Exploratory analysis
│   ├── 03_impact_modeling.ipynb
│   └── 04_forecasting.ipynb
├── reports/
│   ├── FINAL_REPORT.md        Narrative write-up
│   ├── eda_summary.md
│   ├── impact_methodology.md
│   ├── forecast_interpretation.md
│   └── data_enrichment_log.md
├── src/
│   ├── fi_models.py           All model logic: dates, impact matrix, S-curve fit, scenarios
│   ├── data_enrichment.py     Task 1: raw → processed
│   ├── generate_eda.py        Task 2: notebook 02 + report
│   ├── generate_impact.py     Task 3: impact matrix + notebook 03 + report
│   ├── generate_forecasts.py  Task 4: forecasts.csv + notebook 04 + report
│   ├── nb_utils.py            Notebook writer used by the generators
│   └── convert.py             .xlsx → .csv utility for raw workbooks
├── .streamlit/config.toml     Dashboard theme
└── requirements.txt
```

## Quick start

Requires Python 3.10+. On Windows, install from [python.org](https://www.python.org/downloads/windows/) and tick *Add python.exe to PATH*.

```bash
git clone https://github.com/FEBEN-G/Ethiopia-Financial-Inclusion-Forecasting-System.git
cd Ethiopia-Financial-Inclusion-Forecasting-System
```

Windows (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Launch the dashboard from the project root:

```bash
streamlit run dashboard/app.py
```

It opens at `http://localhost:8501`.

## Regenerating outputs

Every processed file, notebook and report is produced by the scripts in `src/`. Run them in order from the project root:

```bash
python src/data_enrichment.py
python src/generate_eda.py
python src/generate_impact.py
python src/generate_forecasts.py
```

Model assumptions (scenario probabilities, usage anchors, pass-through, ceiling search grid) are defined at the top of `src/fi_models.py`. To open the notebooks: `jupyter notebook notebooks/`.

## Methodology

- **Trend.** A logistic S-curve is fitted to the four Findex account-ownership rounds (2014–2024). The fitted ceiling (~51%) is the share of adults reachable with today's products and infrastructure.
- **Events.** Each impact link in `data/processed/impact_links.csv` carries a magnitude and a lag. The not-yet-realised share of each impact is added on top of the trend, ramping linearly over the lag. Impacts on account ownership are scaled by a correction factor (0.32) calibrated on the Telebirr launch: predicted +15 pp versus a realised +4.75 pp in mobile-money accounts.
- **Scenarios.** Pessimistic = trend only. Base = 60% realisation with the correction factor. Optimistic = full realisation at peer-country magnitudes.
- **Usage.** Digital-payment adoption grows from analyst anchors at their compound rate, lifted by usage-pillar impacts with a 50% pass-through. The dataset has no Findex digital-payment observation yet; the anchors are flagged as assumptions throughout.

Details: [`reports/impact_methodology.md`](reports/impact_methodology.md), [`reports/forecast_interpretation.md`](reports/forecast_interpretation.md), [`reports/FINAL_REPORT.md`](reports/FINAL_REPORT.md).

## Author

Feben
