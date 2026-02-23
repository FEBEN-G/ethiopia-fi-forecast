# 🇪🇹 Ethiopia Financial Inclusion Forecasting System

<p align="center">
  <img src="https://img.shields.io/badge/Status-Active-success.svg" alt="Status">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/Framework-Streamlit-red.svg" alt="Streamlit">
  <img src="https://img.shields.io/badge/Theme-Data_Science-purple.svg" alt="Theme">
</p>

---

## 🚀 Overview

The **Ethiopia Financial Inclusion Forecasting System** is a comprehensive, data-driven analytical suite built to map, model, and project the future of digital finance in Ethiopia from 2025 to 2027.

With Ethiopia’s population exceeding 120 million, achieving true financial inclusion is an ambitious goal codified in the **National Financial Inclusion Strategy (NFIS-II)**. This project decodes the impact of recent macroeconomic shifts and policy milestones—from the end of state telecom monopolies to the rollout of the Fayda Digital ID and real-time payment infrastructures.

We move beyond raw numbers to address the _"Missing Millions"_ paradox: why massive mobile money account growth hasn't translated linearly to broader account ownership, and how we can identify the infrastructure ceilings holding back rural penetration.

---

## 🔥 Key Features

- 📊 **Exploratory Data Analysis (EDA)**: Dive deep into the structural realities of access and usage metrics, identifying crucial paradoxes such as the "P2P Tipping Point" over ATM cash usage.
- 🎯 **Event Impact Modeling**: Quantify the lag and elasticity of national events (e.g., Safaricom entry, FX liberalization) on financial behaviors using comparable country mappings.
- 🔮 **Scenario-Based Forecasting**: Projected trends across **Base**, **Optimistic**, and **Pessimistic** scenarios for 2025-2027.
- 📉 **Interactive Dashboard**: A dynamic Streamlit interface offering a real-time window into historical metrics, forecasted trajectories, and inclusion targets.

---

## 📂 Project Structure

```text
ethiopia-fi-forecast/
├── data/
│   ├── raw/                  # Original datasets and reference codes
│   └── processed/            # Cleaned, enriched data & forecasting outputs
├── notebooks/                # Jupyter Notebooks for step-by-step analysis
│   ├── 02_eda.ipynb              # Deep dive into patterns and paradoxes
│   ├── 03_impact_modeling.ipynb  # Deriving event matrices
│   └── 04_forecasting.ipynb      # Trend and scenario modeling
├── src/                      # Source scripts for ETL and generation
├── models/                   # Event-indicator mapping matrices
├── reports/                  # Markdown reports and insights generalizing findings
│   ├── eda_summary.md
│   ├── impact_methodology.md
│   ├── forecast_interpretation.md
│   └── FINAL_REPORT.md       # Comprehensive blog-post style narrative
├── dashboard/
│   └── app.py                # Streamlit dashboard application
└── convert.py                # Initial XLSX to CSV parsing and curation script
```

---

## 🛠️ Quick Start

Want to explore the data locally? Fire up the interactive Streamlit dashboard:

1. **Clone the repository:**

   ```bash
   git clone https://github.com/FEBEN-G/ethiopia-fi-forecast.git
   cd ethiopia-fi-forecast
   ```

2. **Set up the environment:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Launch the Dashboard:**
   ```bash
   streamlit run dashboard/app.py
   ```

A browser window will automatically open, providing a 4-page navigable interface detailing structural insights, interactive event timelines, and scenario-based forecasts.

---

## 🧠 Methodology

Our forecasting engine employs an **event-augmented approach** applied over baseline time-series log-curves. Traditional predictive models (like standard linear regression) tend to wildly overestimate future growth due to the recent hyper-acquisition of secondary telecom/mobile money accounts.

By factoring in **diminishing returns** and an **isolation penalty** for the deeply rural unbanked, our models provide a realistic view of how structural enablers (like the Fayda Digital ID) are the true prerequisites for reaching the remaining 50% of the population.

For the full breakdown of our methodology and assumptions, check out the [`reports/FINAL_REPORT.md`](reports/FINAL_REPORT.md) and [`reports/impact_methodology.md`](reports/impact_methodology.md).

---

<p align="center">
  <i>Built with data, curiosity, and a vision for an inclusive digital Ethiopia. 🌍</i>
</p>
