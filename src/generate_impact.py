"""Task 3: derive the event-indicator impact matrix from the impact links and document it."""
from pathlib import Path

import fi_models as fm
from nb_utils import SETUP_CELL, write_notebook

ROOT = Path(__file__).resolve().parent.parent


def markdown_table(df) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(str(row[c]) for c in cols) + " |")
    return "\n".join(lines)


def main() -> None:
    data = fm.load_data()
    links = fm.load_links()
    matrix = fm.build_impact_matrix(data, links)
    factor = fm.access_correction_factor(data, links)

    fm.MATRIX_FILE.parent.mkdir(parents=True, exist_ok=True)
    matrix.to_csv(fm.MATRIX_FILE, index=False)
    print(f"Impact matrix written to {fm.MATRIX_FILE} ({len(matrix)} rows, access correction factor {factor})")

    # ---- Notebook -------------------------------------------------------------
    cells = [
        ("markdown", "# Task 3: Event Impact Modeling\n\nObjective: Model how events affect financial inclusion indicators by building an event-indicator matrix from the documented impact links, and calibrating it against historical data."),
        ("code", SETUP_CELL),
        ("code", "data = fm.load_data()\nlinks = fm.load_links()\nevents = data[data['record_type'] == 'event']\n\nprint(f'{len(events)} events, {len(links)} impact links ({links[\"impact_estimate\"].notna().sum()} quantified)')"),
        ("markdown", "## Historical Validation\nThe Telebirr launch (May 2021) is the one event whose window is fully covered by two Findex rounds. Its impact link predicted a large uplift to account ownership. We compare that to the realised growth in the mobile money account rate between 2021 and 2024 to derive a **correction factor** for all forward-looking ACCESS impacts. The gap is explained by overlap: most new wallets were opened by people who already had an account."),
        ("code", "mm = fm.observations(data, 'ACC_MM_ACCOUNT')\nexpected = links.loc[(links['parent_id'] == fm.VALIDATION_EVENT) & (links['related_indicator'] == fm.ACCESS_INDICATOR), 'impact_estimate'].iloc[0]\nrealised = mm['value_numeric'].iloc[-1] - mm['value_numeric'].iloc[0]\nfactor = fm.access_correction_factor(data, links)\n\nprint(f'Expected Telebirr uplift:          +{expected:.1f} pp')\nprint(f'Realised MM account growth 21->24: +{realised:.2f} pp')\nprint(f'Access correction factor:          {factor:.2f}x')"),
        ("markdown", "## Event-Indicator Matrix\nEach quantified impact link is joined to its parent event (name, category, date). The correction factor is applied to `ACC_OWNERSHIP` impacts only; usage impacts are left at their literature/empirical estimates."),
        ("code", "matrix = fm.build_impact_matrix(data, links)\ndisplay(matrix[['event_name', 'event_date', 'indicator_effect', 'impact_direction', 'impact_estimate', 'correction_factor', 'adjusted_estimate', 'lag_months', 'evidence_basis']])"),
        ("code", "pivot = matrix.pivot_table(index='event_name', columns='indicator_effect', values='adjusted_estimate', aggfunc='sum')\n\nplt.figure(figsize=(12, 6))\nsns.heatmap(pivot, annot=True, fmt='.1f', cmap='RdYlGn', center=0, linewidths=0.5)\nplt.title('Adjusted impact estimates (pp or %) by event and indicator')\nplt.xlabel('')\nplt.ylabel('')\nplt.show()"),
        ("markdown", "## Methodological Choices\n1. **Linear ramp over the lag**: an event's effect builds up linearly from the event date and is fully realised after `lag_months`.\n2. **Diminishing returns on access**: Ethiopia has reached the 'easily reachable' half of adults, so peer-country impact magnitudes on account ownership are scaled by the empirically derived correction factor above.\n3. **Comparable-country basis**: Safaricom competition and FX-reform estimates are based on Kenyan and Tanzanian liberalisation phases, as documented in `comparable_country`."),
    ]
    write_notebook(ROOT / "notebooks" / "03_impact_modeling.ipynb", cells)

    # ---- Report ---------------------------------------------------------------
    mm = fm.observations(data, "ACC_MM_ACCOUNT")
    expected = links.loc[
        (links["parent_id"] == fm.VALIDATION_EVENT) & (links["related_indicator"] == fm.ACCESS_INDICATOR),
        "impact_estimate",
    ].iloc[0]
    realised = mm["value_numeric"].iloc[-1] - mm["value_numeric"].iloc[0]
    table = matrix[["event_name", "event_date", "indicator_effect", "impact_estimate", "correction_factor", "adjusted_estimate", "lag_months", "evidence_basis"]]

    with open(ROOT / "reports" / "impact_methodology.md", "w", encoding="utf-8") as f:
        f.write(f"""# Task 3: Event Impact Modeling Methodology

## Abstract
This document traces the relationships between major national events and their estimated effect on Access and Usage metrics in Ethiopia. The matrix in `models/impact_matrix.csv` is **derived** from `data/processed/impact_links.csv` by `src/fi_models.build_impact_matrix()`; it is not typed in by hand.

## Mechanism & Assumptions
1. **Diminishing returns on access**: Because Ethiopia has structurally reached the 'easily accessible' half of the population (urban, employed, literate), further product launches yield reduced incremental Access. Event impacts on `ACC_OWNERSHIP` are scaled by a correction factor of **{factor:.2f}x**, calibrated on the Telebirr launch: the impact link predicted +{expected:.0f} pp, while the mobile money account rate grew only +{realised:.2f} pp between the 2021 and 2024 Findex rounds.
2. **Lag effects**: Each impact link carries a `lag_months`; the effect ramps up linearly from the event date and is fully realised after the lag. Policy events carry 12-24 month lags, infrastructure and partnerships 3-6 months.
3. **Usage hypergrowth**: Because access has stabilised, Usage indicators (P2P counts, active users) are left at their literature/empirical magnitudes (correction factor 1.0).

## Derived Matrix
{markdown_table(table)}

Unquantified links (no `impact_estimate`) are excluded from the matrix.
""")
    print("Report written to reports/impact_methodology.md")


if __name__ == "__main__":
    main()
