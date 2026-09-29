import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

# Make `src/fi_models.py` and `dashboard/theme.py` importable regardless of the working directory.
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
import fi_models as fm  # noqa: E402
import theme as ui  # noqa: E402

st.set_page_config(page_title="Ethiopia FI Forecast", page_icon="▲", layout="wide", initial_sidebar_state="collapsed")
st.markdown(ui.CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
@st.cache_data
def load_all():
    data = fm.load_data()
    forecasts = pd.read_csv(fm.FORECAST_FILE)
    matrix = fm.load_matrix()
    links = fm.load_links()
    return data, forecasts, matrix, links


try:
    data, forecasts, matrix, links = load_all()
except FileNotFoundError as exc:
    st.error(
        f"Data file not found: `{exc.filename}`. Run `python src/data_enrichment.py`, "
        "`python src/generate_impact.py` and `python src/generate_forecasts.py` first."
    )
    st.stop()


def latest(code, gender="all"):
    obs = fm.observations(data, code, gender)
    if obs.empty:
        return None, None, None
    prev = obs["value_numeric"].iloc[-2] if len(obs) > 1 else None
    return obs["value_numeric"].iloc[-1], prev, obs["obs_date"].iloc[-1]


def fc(indicator, scenario=None):
    out = forecasts[forecasts["Indicator"] == indicator]
    return out[out["Scenario"] == scenario] if scenario else out


access_hist = fm.observations(data, fm.ACCESS_INDICATOR)
target = fm.national_target(data)
years = sorted(forecasts.loc[forecasts["Scenario"] != "Historical", "Year"].unique())
last_year = int(years[-1])
scenario_names = list(fm.SCENARIOS)


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------
def history_chart(obs: pd.DataFrame, label: str, height=300):
    df = obs[["obs_date", "value_numeric"]].rename(columns={"obs_date": "Date", "value_numeric": "Value"})
    vmin, vmax = float(df["Value"].min()), float(df["Value"].max())
    span = max(vmax - vmin, abs(vmax) * 0.1, 1e-9)
    domain = [max(0.0, vmin - span * 0.35), vmax + span * 0.2]
    base = alt.Chart(df).encode(
        x=alt.X("Date:T", title=None, axis=alt.Axis(format="%Y", tickCount="year")),
        y=alt.Y("Value:Q", title=label, scale=alt.Scale(domain=domain, nice=False)),
        tooltip=[alt.Tooltip("Date:T", format="%b %Y"), alt.Tooltip("Value:Q", format=",.2f")],
    )
    area = base.mark_area(line={"color": ui.WHITE, "strokeWidth": 2}, color=ui.area_gradient(), interpolate="monotone", clip=True)
    points = base.mark_point(filled=True, color=ui.WHITE, size=80, stroke="#000", strokeWidth=2)
    return ui.style(area + points, height)


def forecast_chart(indicator: str, highlight: str, label: str, height=380):
    hist = fc(indicator, "Historical")
    scen = fc(indicator)
    scen = scen[scen["Scenario"] != "Historical"]

    # Extend each scenario line back to the last historical point so the fan is connected.
    lines_df = pd.concat([hist.assign(Scenario=s) for s in scenario_names] + [scen], ignore_index=True)
    wide = scen.pivot(index="Year", columns="Scenario", values="Value").reset_index()
    wide = pd.concat([pd.DataFrame({"Year": hist["Year"], "Pessimistic": hist["Value"], "Optimistic": hist["Value"]}), wide])

    x = alt.X("Year:O", title=None, axis=alt.Axis(labelAngle=0))
    y_scale = alt.Scale(zero=False, padding=24)

    band = alt.Chart(wide).mark_area(color=ui.WHITE, opacity=0.06, interpolate="monotone").encode(
        x=x, y=alt.Y("Pessimistic:Q", scale=y_scale, title=label), y2="Optimistic:Q"
    )
    lines = alt.Chart(lines_df).mark_line(strokeWidth=2, interpolate="monotone").encode(
        x=x,
        y=alt.Y("Value:Q", scale=y_scale, title=label),
        color=alt.Color(
            "Scenario:N",
            scale=alt.Scale(domain=scenario_names, range=[ui.SCENARIO_COLORS[s] for s in scenario_names]),
            legend=alt.Legend(title=None),
        ),
        strokeDash=alt.StrokeDash(
            "Scenario:N",
            scale=alt.Scale(domain=scenario_names, range=[ui.SCENARIO_DASH[s] for s in scenario_names]),
            legend=None,
        ),
        opacity=alt.condition(alt.datum.Scenario == highlight, alt.value(1.0), alt.value(0.55)),
        tooltip=["Scenario:N", "Year:O", alt.Tooltip("Value:Q", format=".1f")],
    )
    points = alt.Chart(lines_df[lines_df["Scenario"] == highlight]).mark_point(
        filled=True, size=90, color=ui.SCENARIO_COLORS[highlight], stroke="#000", strokeWidth=2
    ).encode(x=x, y="Value:Q", tooltip=["Year:O", alt.Tooltip("Value:Q", format=".1f")])
    hist_pt = alt.Chart(hist).mark_point(filled=True, size=140, shape="diamond", color=ui.WHITE).encode(
        x=x, y="Value:Q", tooltip=["Year:O", alt.Tooltip("Value:Q", format=".1f"), "Source:N"]
    )

    return ui.style(band + lines + points + hist_pt, height)


def target_chart(height=340):
    acc = fc(fm.ACCESS_INDICATOR)
    acc = acc[acc["Scenario"] != "Historical"]
    y_max = max(75.0, float(acc["Value"].max()) + 5)
    bars = alt.Chart().mark_bar(cornerRadiusEnd=3, size=28).encode(
        x=alt.X("Scenario:N", title=None, sort=scenario_names, axis=alt.Axis(labels=False, ticks=False, domain=False)),
        y=alt.Y("Value:Q", title="% adults", scale=alt.Scale(domain=[0, y_max])),
        color=alt.Color(
            "Scenario:N",
            scale=alt.Scale(domain=scenario_names, range=[ui.SCENARIO_COLORS[s] for s in scenario_names]),
            legend=alt.Legend(title=None),
        ),
        tooltip=["Year:O", "Scenario:N", alt.Tooltip("Value:Q", format=".1f")],
    )
    labels = alt.Chart().mark_text(dy=-8, color="#a1a1a1", font="Geist Mono", fontSize=11).encode(
        x=alt.X("Scenario:N", sort=scenario_names), y="Value:Q", text=alt.Text("Value:Q", format=".1f")
    )
    layers = [bars, labels]
    if target:
        layers.append(alt.Chart().mark_rule(color="#777", strokeDash=[2, 3]).encode(y=alt.datum(target[0])))
    chart = (
        alt.layer(*layers, data=acc)
        .properties(width=170, height=height)
        .facet(column=alt.Column("Year:O", title=None, header=alt.Header(labelColor="#a1a1a1", labelFont="Geist Mono", labelFontSize=12)))
    )
    return ui.style(chart, height=None)


# ---------------------------------------------------------------------------
# Hero + KPIs
# ---------------------------------------------------------------------------
acc, acc_prev, acc_date = latest(fm.ACCESS_INDICATOR)
tel, _, tel_date = latest("USG_TELEBIRR_USERS")
cross, _, cross_date = latest("USG_CROSSOVER")
base_last = float(fc(fm.ACCESS_INDICATOR, "Base").query("Year == @last_year")["Value"].iloc[0])

st.markdown(
    ui.hero(
        f"Ethiopia · Financial Inclusion · {years[0]}–{last_year}",
        'Forecasting the <span class="grad">Missing Millions</span>',
        "Event-augmented scenario forecasts of account ownership and digital payment usage, "
        "built on Global Findex, NBE, EthSwitch and operator data.",
    ),
    unsafe_allow_html=True,
)

st.markdown(
    ui.kpi_grid(
        [
            {"label": f"Account ownership · {acc_date.year}", "value": f"{acc:.0f}%", "pill": f"{acc - acc_prev:+.0f}pp", "delta": "vs previous Findex round"},
            {"label": f"Telebirr users · {tel_date.year}", "value": f"{tel / 1e6:.1f}M", "delta": "≈ 65M mobile-money accounts opened since 2021"},
            {"label": f"P2P / ATM crossover · {cross_date.year}", "value": f"{cross:.2f}", "pill": "milestone", "delta": "digital P2P transfers exceed ATM cash"},
            {"label": f"Base forecast · {last_year}", "value": f"{base_last:.1f}%", "pill": "model", "delta": f"vs {target[0]:.0f}% NFIS-II target" if target else "account ownership"},
        ]
    ),
    unsafe_allow_html=True,
)

tab_overview, tab_trends, tab_forecasts, tab_targets, tab_model = st.tabs(["Overview", "Trends", "Forecasts", "Targets", "Model"])


# ---------------------------------------------------------------------------
# Overview
# ---------------------------------------------------------------------------
with tab_overview:
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown(
            ui.card(
                "The 'Missing Millions' paradox",
                "<p>Despite roughly 65 million new mobile money accounts since 2021, Findex account ownership grew by only "
                "3 percentage points. New wallets were opened overwhelmingly by people who already had an account — "
                "multi-banking among the urban included rather than a bridge to the rural excluded.</p>",
            ),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            ui.card(
                "The P2P tipping point",
                f"<p>For the first time, digital P2P transfers exceeded ATM cash withdrawals on the EthSwitch network "
                f"(ratio {cross:.2f}). Access has hit an infrastructure ceiling, but usage among the included is accelerating — "
                "the two dimensions have decoupled.</p>",
            ),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:36px'></div>", unsafe_allow_html=True)
    c3, c4 = st.columns([3, 2], gap="large")
    with c3:
        st.markdown(ui.section("Account ownership", "Global Findex, % of adults with an account"), unsafe_allow_html=True)
        st.altair_chart(history_chart(access_hist, "% adults"), width="stretch", theme=None)
    with c4:
        st.markdown(ui.section("Event timeline", "Structural events in the dataset"), unsafe_allow_html=True)
        events = data[data["record_type"] == "event"].sort_values("obs_date", ascending=False)
        st.markdown(ui.timeline(events), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Trends
# ---------------------------------------------------------------------------
with tab_trends:
    obs = data[data["record_type"] == "observation"].copy()
    obs["value_numeric"] = pd.to_numeric(obs["value_numeric"], errors="coerce")

    ca, cb = st.columns([2, 1])
    with ca:
        indicator = st.selectbox("Indicator", sorted(obs["indicator"].unique()), label_visibility="collapsed")
    subset = obs[obs["indicator"] == indicator].sort_values("obs_date")
    genders = list(subset["gender"].unique())
    with cb:
        if len(genders) > 1:
            gender = st.segmented_control("Gender", genders, default=genders[0], label_visibility="collapsed") or genders[0]
            subset = subset[subset["gender"] == gender]

    unit = subset["unit"].iloc[0] if not subset.empty else ""
    code = subset["indicator_code"].iloc[0] if not subset.empty else ""
    st.markdown(ui.section(indicator, f"<span class='mono'>{code}</span> · {len(subset)} observation(s) · unit: {unit}"), unsafe_allow_html=True)
    if len(subset) > 1:
        st.altair_chart(history_chart(subset, unit), width="stretch", theme=None)
    else:
        st.markdown(
            ui.card("Single observation", f"<div class='big'>{subset['value_numeric'].iloc[0]:,.2f} {unit}</div>"
                    f"<p>{subset['obs_date'].iloc[0]:%b %Y} · {subset['source_name'].iloc[0]}</p>"),
            unsafe_allow_html=True,
        )
    st.dataframe(
        subset[["obs_date", "value_numeric", "unit", "gender", "source_name", "confidence"]]
        .assign(obs_date=lambda d: d["obs_date"].dt.date)
        .rename(columns={"obs_date": "Date", "value_numeric": "Value", "unit": "Unit", "gender": "Gender", "source_name": "Source", "confidence": "Confidence"}),
        hide_index=True,
        width="stretch",
    )


# ---------------------------------------------------------------------------
# Forecasts
# ---------------------------------------------------------------------------
with tab_forecasts:
    labels = {fm.ACCESS_INDICATOR: "Account ownership (Access)", fm.USAGE_INDICATOR: "Digital payment adoption (Usage)"}
    ca, cb = st.columns([2, 1])
    codes_by_label = {v: k for k, v in labels.items()}
    with ca:
        chosen = st.segmented_control(
            "Indicator", list(labels.values()), default=labels[fm.ACCESS_INDICATOR], label_visibility="collapsed"
        )
        indicator_fc = codes_by_label.get(chosen, fm.ACCESS_INDICATOR)
    with cb:
        scenario = st.segmented_control("Scenario", scenario_names, default="Base", label_visibility="collapsed") or "Base"

    cfg = fm.SCENARIOS[scenario]
    st.markdown(
        ui.section(
            f"{labels[indicator_fc]} · {scenario}",
            f"Event realisation <span class='mono'>{cfg['realisation']:.0%}</span> · "
            f"access dampening <span class='mono'>{'on' if cfg['access_dampening'] else 'off'}</span> · "
            "shaded band = Pessimistic–Optimistic range",
        ),
        unsafe_allow_html=True,
    )
    st.altair_chart(forecast_chart(indicator_fc, scenario, "% adults"), width="stretch", theme=None)

    sel = fc(indicator_fc)
    sel = sel[sel["Scenario"].isin(["Historical", scenario])].sort_values("Year")
    c1, c2 = st.columns([3, 1], gap="large")
    with c1:
        st.dataframe(sel, hide_index=True, width="stretch")
    with c2:
        rows = [(f"{int(r.Year)}", f"{r.Value:.1f}%") for r in sel.itertuples() if r.Scenario != "Historical"]
        st.markdown(ui.card(f"{scenario} path", ui.kv_rows(rows)), unsafe_allow_html=True)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.download_button(
            "Download CSV", sel.to_csv(index=False).encode("utf-8"),
            file_name=f"forecast_{indicator_fc}_{scenario}.csv", mime="text/csv", width="stretch",
        )
    if indicator_fc == fm.USAGE_INDICATOR:
        st.caption("The historical usage value is an analyst assumption; the dataset has no Findex digital-payment observation yet.")


# ---------------------------------------------------------------------------
# Targets
# ---------------------------------------------------------------------------
with tab_targets:
    if target:
        st.markdown(
            ui.section("Progress toward NFIS-II", f"National target: <span class='mono'>{target[0]:.0f}%</span> account ownership by {target[1]}"),
            unsafe_allow_html=True,
        )
    c1, c2 = st.columns([3, 2], gap="large")
    with c1:
        st.altair_chart(target_chart(), width="stretch", theme=None)
    with c2:
        acc_last = fc(fm.ACCESS_INDICATOR).query("Year == @last_year").set_index("Scenario")["Value"]
        bars = "".join(ui.progress(s, float(acc_last[s]), target[0] if target else 100, f"· {last_year}") for s in scenario_names)
        gap = (target[0] - float(acc_last["Base"])) if target else 0
        st.markdown(
            ui.card(
                "Gap analysis",
                bars + f"<p>Under the Base scenario the gap to the target is <b style='color:#fff'>{gap:.1f} pp</b> in {last_year}. "
                "Closing it requires structural change in rural connectivity and affordability, not more secondary accounts.</p>",
            ),
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
with tab_model:
    results = fm.run_forecasts(data, matrix)
    params = results["access"]["params"]
    factor = fm.access_correction_factor(data, links)

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        st.markdown(
            ui.card(
                "Trend model",
                f"<div class='big'>L = {params['L']:.1f}%</div>"
                + ui.kv_rows([("form", "logistic S-curve"), ("growth k", f"{params['k']:.3f} /yr"), ("SSE", f"{params['sse']:.2f}"), ("fit points", f"{len(access_hist)} Findex rounds")]),
            ),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            ui.card(
                "Access correction",
                f"<div class='big'>{factor:.2f}×</div>"
                + ui.kv_rows([("calibrated on", "Telebirr launch"), ("predicted", "+15 pp"), ("realised (MM acct)", "+4.75 pp"), ("applies to", fm.ACCESS_INDICATOR)]),
            ),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            ui.card(
                "Scenarios",
                ui.kv_rows([(s, f"p={c['realisation']:.1f} · damp={'on' if c['access_dampening'] else 'off'}") for s, c in fm.SCENARIOS.items()])
                + ui.kv_rows([("usage anchors", ", ".join(f"{k}: {v:.0f}%" for k, v in fm.USAGE_ANCHORS.items())), ("pass-through", f"{fm.USAGE_PASSTHROUGH:.0%}")]),
            ),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:32px'></div>", unsafe_allow_html=True)
    st.markdown(ui.section("Impact matrix", "Derived from <span class='mono'>impact_links.csv</span> · not-yet-realised share of each impact is added to the trend, ramped over its lag"), unsafe_allow_html=True)
    st.dataframe(
        matrix[["event_name", "event_date", "indicator_effect", "impact_estimate", "correction_factor", "adjusted_estimate", "lag_months", "evidence_basis", "comparable_country"]]
        .assign(event_date=lambda d: d["event_date"].dt.date)
        .rename(columns={"event_name": "Event", "event_date": "Date", "indicator_effect": "Indicator", "impact_estimate": "Estimate",
                         "correction_factor": "Factor", "adjusted_estimate": "Adjusted", "lag_months": "Lag (m)", "evidence_basis": "Evidence", "comparable_country": "Comparable"}),
        hide_index=True,
        width="stretch",
    )

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    st.markdown(ui.section("Base-scenario contributions", "Percentage points added to account ownership per event"), unsafe_allow_html=True)
    contrib = results["access"]["contributions"]["Base"].copy()
    contrib.columns = [str(y) for y in results["access"]["years"]]
    st.dataframe(contrib.round(2), width="stretch")


st.markdown(ui.footer("ETHIOPIA FI FORECASTING SYSTEM", "BUILT BY FEBEN · MODEL v2 · src/fi_models.py"), unsafe_allow_html=True)
