"""Shared modelling utilities for the Ethiopia Financial Inclusion forecasting pipeline.

Everything that turns the unified dataset into an impact matrix and into scenario
forecasts lives here, so that the generator scripts, the notebooks and the Streamlit
dashboard all use exactly the same logic and assumptions.

Pipeline:
    data/processed/*.csv  --build_impact_matrix()-->  models/impact_matrix.csv
    models/impact_matrix.csv + data  --run_forecasts()-->  data/processed/forecasts.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "processed" / "ethiopia_fi_unified_data.csv"
LINKS_FILE = ROOT / "data" / "processed" / "impact_links.csv"
MATRIX_FILE = ROOT / "models" / "impact_matrix.csv"
FORECAST_FILE = ROOT / "data" / "processed" / "forecasts.csv"

# ---------------------------------------------------------------------------
# Model assumptions. Change them here and re-run the pipeline.
# ---------------------------------------------------------------------------
FORECAST_YEARS = [2025, 2026, 2027]

# Findex field work happens late in the year, so a "year" forecast is evaluated at
# year + SURVEY_OFFSET (decimal years). The 2024 observation is dated 2024-11-29.
SURVEY_OFFSET = 11 / 12

# Scenario definitions.
#   realisation      : probability that the remaining event impacts materialise.
#   access_dampening : apply the empirically derived correction factor to ACCESS impacts
#                      (multi-banking / overlap of new accounts among the already-banked).
SCENARIOS = {
    "Pessimistic": {"realisation": 0.0, "access_dampening": True},
    "Base": {"realisation": 0.6, "access_dampening": True},
    "Optimistic": {"realisation": 1.0, "access_dampening": False},
}

# Candidate saturation ceilings (% adults) searched when fitting the access S-curve.
CEILING_GRID = np.arange(50.0, 100.01, 0.5)

# Digital payment adoption (% adults who made/received a digital payment).
# The unified dataset has no observation for this indicator yet, so these anchors are
# analyst assumptions carried over from the original analysis. Replace them with Findex
# values (indicator code USG_DIGITAL_PAYMENT) once added to the dataset.
USAGE_INDICATOR = "USG_DIGITAL_PAYMENT"
USAGE_ANCHORS = {2021: 30.0, 2024: 35.0}
# Share of a relative increase in transaction activity (P2P count, active users) that
# converts into new digital-payment adopters. 0.5 = a 10 % rise in activity lifts the
# adoption rate by 5 % (relative).
USAGE_PASSTHROUGH = 0.5

ACCESS_INDICATOR = "ACC_OWNERSHIP"
VALIDATION_EVENT = "EVT_0001"  # Telebirr launch, used to calibrate the correction factor


# ---------------------------------------------------------------------------
# Dates
# ---------------------------------------------------------------------------
def excel_to_datetime(serial) -> pd.Series:
    """Convert Excel serial day numbers (e.g. 45625.0) to pandas Timestamps."""
    return pd.to_datetime(pd.to_numeric(serial, errors="coerce"), unit="D", origin="1899-12-30")


def to_decimal_year(dates) -> pd.Series:
    """Convert datetimes to decimal years (2024-07-01 -> ~2024.5)."""
    dates = pd.to_datetime(pd.Series(dates))
    days_in_year = np.where(dates.dt.is_leap_year, 366, 365)
    return dates.dt.year + (dates.dt.dayofyear - 1) / days_in_year


def load_data(path: Path | str = DATA_FILE) -> pd.DataFrame:
    """Load the unified dataset and add parsed `obs_date` and decimal `year` columns."""
    df = pd.read_csv(path)
    df["obs_date"] = excel_to_datetime(df["observation_date"])
    df["year"] = to_decimal_year(df["obs_date"])
    return df


def load_links(path: Path | str = LINKS_FILE) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["impact_estimate"] = pd.to_numeric(df["impact_estimate"], errors="coerce")
    df["lag_months"] = pd.to_numeric(df["lag_months"], errors="coerce").fillna(0)
    return df


def observations(data: pd.DataFrame, indicator_code: str, gender: str = "all") -> pd.DataFrame:
    mask = (
        (data["record_type"] == "observation")
        & (data["indicator_code"] == indicator_code)
        & (data["gender"] == gender)
    )
    out = data.loc[mask].sort_values("obs_date").copy()
    out["value_numeric"] = pd.to_numeric(out["value_numeric"], errors="coerce")
    return out


# ---------------------------------------------------------------------------
# Impact matrix
# ---------------------------------------------------------------------------
def access_correction_factor(data: pd.DataFrame, links: pd.DataFrame) -> float:
    """Realised / expected uplift, validated on the Telebirr launch.

    The Telebirr impact link predicted a +X pp effect on account ownership. Between the
    2021 and 2024 Findex rounds the mobile-money account rate only rose by a fraction of
    that, because most new wallets were opened by people who already had an account.
    The ratio is applied to every forward-looking ACCESS impact.
    """
    mm = observations(data, "ACC_MM_ACCOUNT")
    realised = mm["value_numeric"].iloc[-1] - mm["value_numeric"].iloc[0]
    expected = links.loc[
        (links["parent_id"] == VALIDATION_EVENT) & (links["related_indicator"] == ACCESS_INDICATOR),
        "impact_estimate",
    ].iloc[0]
    return round(float(realised / expected), 2)


def build_impact_matrix(data: pd.DataFrame, links: pd.DataFrame) -> pd.DataFrame:
    """Join impact links to their parent events and apply the access correction factor."""
    events = data.loc[data["record_type"] == "event", ["record_id", "indicator", "category", "obs_date"]]
    events = events.rename(
        columns={"record_id": "event_id", "indicator": "event_name", "category": "event_category", "obs_date": "event_date"}
    )
    quantified = links.dropna(subset=["impact_estimate"])
    merged = quantified.merge(events, left_on="parent_id", right_on="event_id", how="inner")

    factor = access_correction_factor(data, links)
    merged["correction_factor"] = np.where(merged["related_indicator"] == ACCESS_INDICATOR, factor, 1.0)
    merged["adjusted_estimate"] = merged["impact_estimate"] * merged["correction_factor"]

    matrix = merged[
        [
            "event_id", "event_name", "event_category", "event_date", "pillar", "related_indicator",
            "impact_direction", "value_type", "unit", "impact_estimate", "correction_factor",
            "adjusted_estimate", "lag_months", "evidence_basis", "comparable_country", "record_id",
        ]
    ].rename(columns={"related_indicator": "indicator_effect", "record_id": "impact_link_id"})
    matrix["event_date"] = matrix["event_date"].dt.strftime("%Y-%m-%d")
    return matrix.sort_values(["event_date", "event_id"]).reset_index(drop=True)


def load_matrix(path: Path | str = MATRIX_FILE) -> pd.DataFrame:
    matrix = pd.read_csv(path, parse_dates=["event_date"])
    matrix["event_year"] = to_decimal_year(matrix["event_date"])
    return matrix


# ---------------------------------------------------------------------------
# Trend models
# ---------------------------------------------------------------------------
def fit_logistic(t: np.ndarray, y: np.ndarray, ceilings=CEILING_GRID) -> dict:
    """Fit y = L / (1 + exp(-(k t + b))) by grid-searching L and regressing the logit.

    The fitted ceiling L is the "infrastructure ceiling": the share of adults that the
    current mix of products and infrastructure can reach without a structural change.
    """
    t = np.asarray(t, dtype=float)
    y = np.asarray(y, dtype=float)
    best = None
    for L in ceilings:
        if L <= y.max():
            continue
        z = np.log(y / (L - y))
        k, b = np.polyfit(t, z, 1)
        sse = float(((logistic(t, {"L": L, "k": k, "b": b}) - y) ** 2).sum())
        if best is None or sse < best["sse"]:
            best = {"L": float(L), "k": float(k), "b": float(b), "sse": sse}
    if best is None:
        raise ValueError("No ceiling in the grid exceeds the observed maximum.")
    return best


def logistic(t, params: dict) -> np.ndarray:
    t = np.asarray(t, dtype=float)
    return params["L"] / (1.0 + np.exp(-(params["k"] * t + params["b"])))


def compound_growth_rate(anchors: dict) -> float:
    years = sorted(anchors)
    first, last = anchors[years[0]], anchors[years[-1]]
    return (last / first) ** (1.0 / (years[-1] - years[0])) - 1.0


# ---------------------------------------------------------------------------
# Event augmentation
# ---------------------------------------------------------------------------
def realised_fraction(t, event_year: float, lag_months: float) -> np.ndarray:
    """Share of an event's full effect realised by time t (linear ramp over the lag)."""
    lag_years = max(float(lag_months), 1.0) / 12.0
    return np.clip((np.asarray(t, dtype=float) - event_year) / lag_years, 0.0, 1.0)


def event_contributions(
    matrix: pd.DataFrame,
    indicator_codes,
    t_last: float,
    horizon_t,
    realisation: float,
    use_adjusted: bool,
) -> pd.DataFrame:
    """Per-event uplift at each horizon point, net of what was already realised by t_last.

    Returns a DataFrame indexed by event name with one column per horizon point.
    """
    horizon_t = np.asarray(horizon_t, dtype=float)
    rows = matrix[matrix["indicator_effect"].isin(list(indicator_codes))]
    out = {}
    for _, r in rows.iterrows():
        estimate = r["adjusted_estimate"] if use_adjusted else r["impact_estimate"]
        remaining = realised_fraction(horizon_t, r["event_year"], r["lag_months"]) - realised_fraction(
            t_last, r["event_year"], r["lag_months"]
        )
        contribution = realisation * estimate * remaining
        label = f"{r['event_name']} -> {r['indicator_effect']}"
        out[label] = out.get(label, 0) + contribution
    return pd.DataFrame(out, index=horizon_t).T


# ---------------------------------------------------------------------------
# Forecasts
# ---------------------------------------------------------------------------
def forecast_access(data: pd.DataFrame, matrix: pd.DataFrame, years=FORECAST_YEARS) -> dict:
    hist = observations(data, ACCESS_INDICATOR)
    t = hist["year"].to_numpy()
    y = hist["value_numeric"].to_numpy()
    params = fit_logistic(t, y)
    t_last = float(t[-1])
    horizon_t = np.array(years, dtype=float) + SURVEY_OFFSET
    trend = logistic(horizon_t, params)

    scenarios, contributions = {}, {}
    for name, cfg in SCENARIOS.items():
        contrib = event_contributions(
            matrix, [ACCESS_INDICATOR], t_last, horizon_t, cfg["realisation"], cfg["access_dampening"]
        )
        uplift = contrib.sum(axis=0).to_numpy() if not contrib.empty else np.zeros_like(trend)
        scenarios[name] = np.minimum(trend + uplift, 100.0)
        contributions[name] = contrib

    return {
        "indicator": ACCESS_INDICATOR,
        "history": hist[["obs_date", "year", "value_numeric", "source_name"]],
        "params": params,
        "trend": trend,
        "years": list(years),
        "scenarios": scenarios,
        "contributions": contributions,
    }


def forecast_usage(matrix: pd.DataFrame, years=FORECAST_YEARS, anchors=USAGE_ANCHORS) -> dict:
    growth = compound_growth_rate(anchors)
    anchor_years = sorted(anchors)
    t_last = anchor_years[-1] + SURVEY_OFFSET
    last_value = anchors[anchor_years[-1]]
    horizon_t = np.array(years, dtype=float) + SURVEY_OFFSET
    trend = last_value * (1.0 + growth) ** (horizon_t - t_last)

    # Percentage-type USAGE impacts (P2P counts, active users) are treated as relative
    # increases in transaction activity that partially convert into adoption.
    usage_codes = matrix.loc[
        (matrix["pillar"] == "USAGE") & (matrix["value_type"] == "percentage"), "indicator_effect"
    ].unique()

    scenarios, contributions = {}, {}
    for name, cfg in SCENARIOS.items():
        contrib = event_contributions(matrix, usage_codes, t_last, horizon_t, cfg["realisation"], use_adjusted=True)
        relative = contrib.sum(axis=0).to_numpy() / 100.0 if not contrib.empty else np.zeros_like(trend)
        scenarios[name] = np.minimum(trend * (1.0 + USAGE_PASSTHROUGH * relative), 100.0)
        contributions[name] = contrib

    history = pd.DataFrame(
        {
            "year": [yr + SURVEY_OFFSET for yr in anchor_years],
            "value_numeric": [anchors[yr] for yr in anchor_years],
            "source_name": "Assumed anchor (no Findex observation in dataset)",
        }
    )
    return {
        "indicator": USAGE_INDICATOR,
        "history": history,
        "growth": growth,
        "trend": trend,
        "years": list(years),
        "scenarios": scenarios,
        "contributions": contributions,
    }


def to_forecast_table(result: dict) -> pd.DataFrame:
    """Flatten a forecast result into the long table used by forecasts.csv / dashboard."""
    hist = result["history"].iloc[-1]
    rows = [
        {
            "Year": int(round(hist["year"] - SURVEY_OFFSET)),
            "Indicator": result["indicator"],
            "Scenario": "Historical",
            "Value": round(float(hist["value_numeric"]), 2),
            "Lower_Bound": round(float(hist["value_numeric"]), 2),
            "Upper_Bound": round(float(hist["value_numeric"]), 2),
            "Source": hist["source_name"],
        }
    ]
    s = result["scenarios"]
    for i, year in enumerate(result["years"]):
        for name in SCENARIOS:
            value = float(s[name][i])
            lower = float(s["Pessimistic"][i]) if name == "Base" else value
            upper = float(s["Optimistic"][i]) if name == "Base" else value
            rows.append(
                {
                    "Year": year,
                    "Indicator": result["indicator"],
                    "Scenario": name,
                    "Value": round(value, 2),
                    "Lower_Bound": round(lower, 2),
                    "Upper_Bound": round(upper, 2),
                    "Source": "Model",
                }
            )
    return pd.DataFrame(rows)


def run_forecasts(data: pd.DataFrame | None = None, matrix: pd.DataFrame | None = None) -> dict:
    """Run both forecasts and return the results plus the combined long table."""
    data = load_data() if data is None else data
    matrix = load_matrix() if matrix is None else matrix
    access = forecast_access(data, matrix)
    usage = forecast_usage(matrix)
    table = pd.concat([to_forecast_table(access), to_forecast_table(usage)], ignore_index=True)
    return {"access": access, "usage": usage, "table": table}


def national_target(data: pd.DataFrame, indicator_code: str = ACCESS_INDICATOR) -> tuple[float, int] | None:
    """Return (value, year) of the NFIS-II target for an indicator, if present."""
    targets = data[(data["record_type"] == "target") & (data["indicator_code"] == indicator_code)]
    if targets.empty:
        return None
    row = targets.sort_values("obs_date").iloc[0]
    return float(row["value_numeric"]), int(row["obs_date"].year)
