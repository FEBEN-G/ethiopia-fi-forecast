# Ethiopia Financial Inclusion Forecasting System

This repository contains the data extraction, exploratory data analysis, event impact modeling, and forecasting for Ethiopia's financial inclusion metrics spanning 2025-2027.

## Project Structure

```
ethiopia-fi-forecast/
├── data/
│   ├── raw/                  # Original Excel sheets parsed into CSVs
│   └── processed/            # Enriched data and forecasting outputs
├── notebooks/                # Jupyter Notebooks for EDA and Modeling
│   ├── 02_eda.ipynb
│   ├── 03_impact_modeling.ipynb
│   └── 04_forecasting.ipynb
├── src/                      # Source scripts
├── models/                   # Event-indicator mapping matrices
├── reports/                  # Markdown reports and insights summarizing findings
│   ├── eda_summary.md
│   ├── impact_methodology.md
│   ├── forecast_interpretation.md
│   └── FINAL_REPORT.md     # The final comprehensive blog-post style report
├── dashboard/
│   └── app.py                # Streamlit dashboard application
└── convert.py                # Initial parsing script for data curation
```

## Running the Dashboard Locally

To interactively view the insights and forecasts, you can launch the Streamlit dashboard:

1. Ensure the virtual environment is activated:
   ```bash
   source venv/bin/activate
   ```
2. Run the application from the project root:
   ```bash
   streamlit run dashboard/app.py
   ```

A web browser will open displaying the 4-page dashboard covering the structural insights, event history, forecasted trends, and national projection targets.

## Methodology

The forecasts are built on an event-augmented approach applied to baseline time-series log-curves. Due to extreme elasticity and the "missing millions" overlap effect observed in recent telco/mobile money user acquisition, traditional predictive models highly overestimate absolute real-world access growth. For a detailed breakdown of the model, refer to `reports/impact_methodology.md`.
