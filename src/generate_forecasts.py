"""Task 4: run the scenario forecasts, write forecasts.csv, the notebook and the report."""
from pathlib import Path

import fi_models as fm
from nb_utils import SETUP_CELL, write_notebook

ROOT = Path(__file__).resolve().parent.parent


def first_year_reaching(years, values, threshold):
    for year, value in zip(years, values):
        if value >= threshold:
            return year
    return None


def main() -> None:
    data = fm.load_data()
    matrix = fm.load_matrix()
    results = fm.run_forecasts(data, matrix)
    access, usage, table = results["access"], results["usage"], results["table"]

    fm.FORECAST_FILE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(fm.FORECAST_FILE, index=False)
    print(f"Forecasts written to {fm.FORECAST_FILE}")
    print(table.to_string(index=False))

    # ---- Notebook -------------------------------------------------------------
    cells = [
        ("markdown", "# Task 4: Forecasting Access and Usage\n\nObjective: Forecast Account Ownership (Access) and Digital Payment Usage for 2025-2027 using a saturating trend model, event-augmented scenarios, and the impact matrix from Task 3.\n\nAll model logic lives in `src/fi_models.py`; this notebook walks through it step by step."),
        ("code", SETUP_CELL),
        ("code", "data = fm.load_data()\nmatrix = fm.load_matrix()\n\nprint('Scenario assumptions:')\nfor name, cfg in fm.SCENARIOS.items():\n    print(f\"  {name:12s} realisation={cfg['realisation']:.1f}  access_dampening={cfg['access_dampening']}\")"),
        ("markdown", "## Base Trend: Logistic (S-curve) Fit\nWith only four Findex points (2014, 2017, 2021, 2024) a linear regression would extrapolate the fast 2014-2021 growth and ignore the 2021-2024 plateau. A logistic curve with a fitted ceiling captures the plateau: the ceiling `L` is the share of adults reachable with today's products and infrastructure."),
        ("code", "access = fm.forecast_access(data, matrix)\nhist = access['history']\nparams = access['params']\nprint(f\"Fitted ceiling L = {params['L']:.1f}%, growth rate k = {params['k']:.3f}/yr, SSE = {params['sse']:.2f}\")\n\ncurve_t = np.linspace(2014, 2028, 200)\nplt.figure(figsize=(10, 6))\nplt.plot(hist['year'], hist['value_numeric'], 'ko', markersize=9, label='Findex observations')\nplt.plot(curve_t, fm.logistic(curve_t, params), 'b-', alpha=0.7, label='Logistic fit')\nplt.axhline(params['L'], color='gray', linestyle=':', label=f\"Fitted ceiling ({params['L']:.0f}%)\")\nplt.title('Account Ownership: Saturating Trend')\nplt.ylabel('% Adults')\nplt.legend()\nplt.show()"),
        ("markdown", "## Event-Augmented Scenarios\nForward-looking impacts from the matrix (currently the Fayda Digital ID for account ownership) are added on top of the trend. Only the share of each effect **not yet realised** at the last observation is added, so nothing is double counted.\n\n* **Pessimistic**: trend only, no further event realisation.\n* **Base**: 60% probability of realisation, with the access correction factor applied.\n* **Optimistic**: full realisation at peer-country magnitudes (Fayda breaks the access ceiling into unbanked populations)."),
        ("code", "years = access['years']\nsc = access['scenarios']\ntarget = fm.national_target(data)\n\nplt.figure(figsize=(10, 6))\nplt.plot(hist['year'], hist['value_numeric'], 'ko-', label='Historical Findex')\nplt.plot(years, sc['Base'], 'b--o', label='Base')\nplt.plot(years, sc['Optimistic'], 'g--o', label='Optimistic')\nplt.plot(years, sc['Pessimistic'], 'r--o', label='Pessimistic')\nplt.fill_between(years, sc['Pessimistic'], sc['Optimistic'], color='gray', alpha=0.2, label='Scenario range')\nif target:\n    plt.axhline(target[0], color='gold', linestyle=':', label=f'NFIS-II Target ({target[0]:.0f}% by {target[1]})')\nplt.legend()\nplt.title('Account Ownership Forecasts (2025-2027)')\nplt.ylabel('% Adults')\nplt.show()\n\ndisplay(pd.DataFrame(sc, index=years).round(1))"),
        ("markdown", "### Event contributions (Base scenario, percentage points)"),
        ("code", "contrib = access['contributions']['Base'].copy()\ncontrib.columns = years\ndisplay(contrib.round(2))"),
        ("markdown", "## Forecasting Digital Payment Usage\nThe dataset has no direct observation of the share of adults making digital payments, so the trend is anchored on the assumptions in `fm.USAGE_ANCHORS` and grown at their compound annual rate. Usage-pillar impacts (P2P counts, active users) are treated as relative increases in transaction activity, of which `fm.USAGE_PASSTHROUGH` converts into new adopters."),
        ("code", "usage = fm.forecast_usage(matrix)\nsu = usage['scenarios']\nprint(f\"Anchors: {fm.USAGE_ANCHORS}  ->  CAGR {usage['growth']*100:.1f}%/yr, pass-through {fm.USAGE_PASSTHROUGH}\")\n\nplt.figure(figsize=(10, 6))\nplt.plot(usage['history']['year'], usage['history']['value_numeric'], 'ko-', label='Assumed anchors')\nplt.plot(years, su['Base'], 'b--o', label='Base')\nplt.plot(years, su['Optimistic'], 'g--o', label='Optimistic')\nplt.plot(years, su['Pessimistic'], 'r--o', label='Pessimistic')\nplt.fill_between(years, su['Pessimistic'], su['Optimistic'], color='gray', alpha=0.2)\nplt.legend()\nplt.title('Digital Payment Usage Forecasts (2025-2027)')\nplt.ylabel('% Adults')\nplt.show()\n\ndisplay(pd.DataFrame(su, index=years).round(1))"),
        ("markdown", "## Output Table\nThe same table is written to `data/processed/forecasts.csv` by `src/generate_forecasts.py` and consumed by the dashboard."),
        ("code", "table = fm.run_forecasts(data, matrix)['table']\ndisplay(table)"),
        ("markdown", "## Uncertainties & Limitations\n- Four Findex points cannot support multivariate time-series models (ARIMA/Prophet) without overfitting; the logistic fit has three parameters and is intentionally simple.\n- The usage anchors are assumptions, not observations; the usage forecast should be re-run once Findex digital-payment values are added to the dataset.\n- The Base scenario assumes a stable macro-economic environment. Inflation following the FX float could depress transacting balances and push users back to cash."),
    ]
    write_notebook(ROOT / "notebooks" / "04_forecasting.ipynb", cells)

    # ---- Report ---------------------------------------------------------------
    years = access["years"]
    sa, su = access["scenarios"], usage["scenarios"]
    params = access["params"]
    target = fm.national_target(data)
    target_txt = f"{target[0]:.0f}% by {target[1]}" if target else "n/a"

    base_contrib = access["contributions"]["Optimistic"]
    if not base_contrib.empty:
        top_event = base_contrib.iloc[:, -1].idxmax()
        top_value = base_contrib.iloc[:, -1].max()
        largest = f"**{top_event.split(' -> ')[0]}** (+{top_value:.1f} pp on account ownership by {years[-1]} under full realisation)"
    else:
        largest = "n/a"

    base_60 = first_year_reaching(years, sa["Base"], 60)
    opt_60 = first_year_reaching(years, sa["Optimistic"], 60)
    usage_50 = first_year_reaching(years, su["Base"], 50)

    def fmt(values):
        return " / ".join(f"{v:.1f}%" for v in values)

    with open(ROOT / "reports" / "forecast_interpretation.md", "w", encoding="utf-8") as f:
        f.write(f"""# Task 4: Forecast Interpretation

_Generated by `src/generate_forecasts.py`; all numbers below are computed by `src/fi_models.py`._

## Overview
Based on historical trends and the event-indicator impact matrix, we forecast **Access** (Account Ownership) and **Usage** (Digital Payments) for Ethiopia from {years[0]} to {years[-1]} across three scenarios: Pessimistic, Base and Optimistic.

## Method
* **Trend**: logistic S-curve fitted to the Findex account ownership series (2014-2024). Fitted ceiling **{params['L']:.1f}%**, growth rate {params['k']:.3f}/yr.
* **Event augmentation**: the not-yet-realised share of each impact in `models/impact_matrix.csv` is added on top of the trend, ramping linearly over the documented lag.
* **Scenarios**: Pessimistic = trend only; Base = {fm.SCENARIOS['Base']['realisation']:.0%} realisation with the access correction factor; Optimistic = full realisation at peer-country magnitudes.
* **Usage**: compound growth from the anchors {fm.USAGE_ANCHORS} ({usage['growth']*100:.1f}%/yr), lifted by usage-pillar impacts with a {fm.USAGE_PASSTHROUGH:.0%} pass-through.

## Predictions ({years[0]} / {years[1]} / {years[2]})
* **Account Ownership (Access)**
    * Pessimistic: {fmt(sa['Pessimistic'])}
    * Base: {fmt(sa['Base'])}
    * Optimistic: {fmt(sa['Optimistic'])}
    * The NFIS-II target of {target_txt} is out of reach in every scenario. The fitted trend saturates near {params['L']:.0f}%, an 'infrastructure ceiling'. {"The Base scenario reaches 60% in " + str(base_60) + "." if base_60 else "The Base scenario does not reach 60% within the horizon."} {"The Optimistic scenario reaches 60% in " + str(opt_60) + "." if opt_60 else "Even the Optimistic scenario stays below 60% by " + str(years[-1]) + "."}
* **Digital Payment (Usage)**
    * Pessimistic: {fmt(su['Pessimistic'])}
    * Base: {fmt(su['Base'])}
    * Optimistic: {fmt(su['Optimistic'])}
    * Usage grows faster than access in every scenario, driven by interoperability events (M-Pesa/EthSwitch integration, EthioPay) and the digital lending directive. {"The Base scenario crosses 50% in " + str(usage_50) + "." if usage_50 else "The Base scenario stays below 50% within the horizon."}

## Largest Potential Impact
{largest}. The Fayda Digital ID acts as the ultimate enabler, side-stepping the commercial limitations that prevent telecoms and banks from building rural branches out of profitability concerns.

## Key Uncertainties
* Only four Findex observations underpin the access trend; the ceiling estimate is sensitive to the 2024 point.
* The usage anchors are analyst assumptions, not observations.
* Uncertainties are asymmetric to the downside: inflation following the FX float could decrease median balances, forcing users to transact in cash as a coping mechanism against digital fees.
""")
    print("Report written to reports/forecast_interpretation.md")


if __name__ == "__main__":
    main()
