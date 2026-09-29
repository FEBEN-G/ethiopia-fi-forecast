"""Task 2: generate the EDA notebook and summary report."""
from pathlib import Path

from nb_utils import SETUP_CELL, write_notebook

ROOT = Path(__file__).resolve().parent.parent

cells = [
    ("markdown", "# Task 2: Exploratory Data Analysis\n\nObjective: Analyze the data to understand patterns and factors influencing financial inclusion in Ethiopia."),
    ("code", SETUP_CELL),
    ("markdown", "## Dataset Overview\n\nLoad the enriched data from `data/processed`. `fm.load_data()` converts the Excel serial dates in `observation_date` into real timestamps (`obs_date`) and decimal years (`year`)."),
    ("code", "data = fm.load_data()\nlinks = fm.load_links()\n\nprint('Total Records:', len(data))\ndisplay(data['record_type'].value_counts())\ndisplay(data['pillar'].value_counts())\ndisplay(data['confidence'].value_counts())"),
    ("markdown", "Coverage: which indicators have observations in which years?"),
    ("code", "obs = data[data['record_type'] == 'observation']\n\ncoverage = pd.crosstab(obs['indicator'], obs['obs_date'].dt.year).replace(0, '-')\ndisplay(coverage)"),
    ("markdown", "## Access Analysis\n\n### Account Ownership Trajectory (2014-2024)\nEthiopia was first covered by the Global Findex in 2014; the dataset holds the 2014, 2017, 2021 and 2024 rounds."),
    ("code", "acc = fm.observations(data, 'ACC_OWNERSHIP')\n\nplt.figure(figsize=(10, 6))\nplt.plot(acc['obs_date'], acc['value_numeric'], marker='o', linewidth=2, markersize=8)\nfor x, y in zip(acc['obs_date'], acc['value_numeric']):\n    plt.annotate(f'{y:.0f}%', (x, y + 1), ha='center')\n\nplt.title('Account Ownership Rate in Ethiopia (Findex)')\nplt.ylabel('% of Adults')\nplt.xlabel('Year')\nplt.ylim(10, 60)\nplt.show()"),
    ("markdown", "### The 2021-2024 Slowdown\nFrom 2021 to 2024, Account Ownership only grew by 3pp (from 46% to 49%). Given Telebirr gained 54 million accounts and M-Pesa 10.8 million, this growth is paradoxically low. Some hypotheses:\n1. Most Telebirr/M-Pesa accounts were opened by already banked users.\n2. Inactive accounts are not reported by individuals during survey.\n3. Market saturation in urban areas, with infrastructure limiting rural growth."),
    ("markdown", "## Usage Analysis\n\nMobile money account rate vs overall account ownership."),
    ("code", "mm = fm.observations(data, 'ACC_MM_ACCOUNT')\n\nplt.figure(figsize=(10, 6))\nplt.plot(acc['obs_date'], acc['value_numeric'], label='Overall Account Ownership', marker='o')\nplt.plot(mm['obs_date'], mm['value_numeric'], label='Mobile Money Account', marker='s')\nplt.title('Overall vs Mobile Money Account Ownership (Findex)')\nplt.ylabel('% of Adults')\nplt.legend()\nplt.show()"),
    ("markdown", "### P2P vs ATM (Crossover)\nIn FY2024/25, EthSwitch reported that P2P digital transfers surpassed ATM cash withdrawals."),
    ("code", "p2p = fm.observations(data, 'USG_P2P_COUNT')\natm = fm.observations(data, 'USG_ATM_COUNT')\ncrossover = fm.observations(data, 'USG_CROSSOVER')\n\nprint(f\"P2P transactions FY2024/25: {p2p['value_numeric'].iloc[-1] / 1e6:.1f}M\")\nprint(f\"ATM withdrawals FY2024/25:  {atm['value_numeric'].iloc[-1] / 1e6:.1f}M\")\nprint(f\"Reported crossover ratio:   {crossover['value_numeric'].iloc[-1]:.2f}\")\nprint(f\"Implied ratio from counts:  {p2p['value_numeric'].iloc[-1] / atm['value_numeric'].iloc[-1]:.2f}\")"),
    ("markdown", "## Gender Gap\nThe gap in account ownership between men and women, and women's share of mobile money accounts."),
    ("code", "gap = fm.observations(data, 'GEN_GAP_ACC')\nfemale_share = fm.observations(data, 'GEN_MM_SHARE', gender='female')\n\ndisplay(gap[['obs_date', 'value_numeric', 'source_name']])\nprint(f\"Female share of mobile money accounts: {female_share['value_numeric'].iloc[-1]:.0f}%\")"),
    ("markdown", "## Event Timeline\nWhen did events occur, and how does that line up with the account ownership series?"),
    ("code", "events = data[data['record_type'] == 'event'].sort_values('obs_date')\n\nfig, ax = plt.subplots(figsize=(14, 7))\nax.plot(acc['obs_date'], acc['value_numeric'], marker='o', color='blue', label='Account Ownership')\n\nfor _, row in events.iterrows():\n    ax.axvline(x=row['obs_date'], color='red', linestyle='--', alpha=0.5)\n    ax.text(row['obs_date'], 12, row['indicator'], rotation=90, verticalalignment='bottom', fontsize=9)\n\nax.set_ylabel('% of Adults')\nax.set_ylim(10, 60)\nplt.title('Events and Account Ownership Timeline')\nplt.legend()\nplt.show()"),
    ("markdown", "## Key Insights Summary\n\n1. **The 'Missing Millions' Paradox**: Between 2021 and 2024, over 65 million mobile money accounts were opened in Ethiopia, yet the Findex Account Ownership metric only rose 3pp (46% to 49%). This indicates heavy multi-banking and overlap: new digital products were primarily adopted by the already-banked upper and middle class.\n\n2. **P2P Overtaking ATMs**: For the first time, digital P2P transfers have exceeded ATM cash withdrawals via the EthSwitch network. This is a monumental shift from a cash-dependent system to a digital-first transacting culture.\n\n3. **Gender Gap Remains Persistent**: Despite rapid overall growth, the gender gap in account ownership is stalled at approximately 18-20pp. Furthermore, female share of mobile money accounts is critically low (14%), showing digital tools alone don't bridge access divides without targeted interventions.\n\n4. **Infrastructure as a Ceiling**: Growth is constrained by macro-level proxy enablers such as smartphone penetration (~25%) and 4G coverage. Access cannot scale into deep rural areas without concurrent growth in affordability and infrastructure.\n\n5. **Interoperability Catalyzes Usage**: The integration of M-Pesa into the national switch, and the planned EthioPay rollout, show that closed-loop systems are transitioning to open interoperable ecosystems, directly driving the crossover ratio above 1.0."),
]

write_notebook(ROOT / "notebooks" / "02_eda.ipynb", cells)

with open(ROOT / "reports" / "eda_summary.md", "w", encoding="utf-8") as f:
    f.write("""# Task 2: Exploratory Data Analysis Summary

### Data Quality Assessment & Limitations
- **Sparsity**: Findex points are only available every ~3 years (2014, 2017, 2021, 2024).
- **Divergence**: Massive divergence between supply-side data (65M+ accounts registered) and demand-side survey data (only 49% account ownership).
- **Attribution**: It is difficult to isolate the exact impact of single policies when multiple major interventions (Safaricom launch, Telebirr scale-up, FX reform) happened within a 2-3 year window.
- **Dates**: `observation_date` is stored as Excel serial numbers in the raw data; all analysis converts it to real dates via `fi_models.load_data()`.

### 5 Key Insights
1. **The 'Missing Millions' Paradox**: Between 2021 and 2024, over 65 million mobile money accounts were opened in Ethiopia, yet the Findex Account Ownership metric only rose 3pp (46% to 49%). This indicates heavy multi-banking and overlap: new digital products were primarily adopted by the already-banked upper and middle class.
2. **P2P Overtaking ATMs**: For the first time, digital P2P transfers have exceeded ATM cash withdrawals via the EthSwitch network. This is a monumental shift from a cash-dependent system to a digital-first transacting culture.
3. **Gender Gap Remains Persistent**: Despite rapid overall growth, the gender gap in account ownership is stalled at approximately 18-20pp. Furthermore, female share of mobile money accounts is critically low (14%), showing digital tools alone don't bridge access divides without targeted interventions.
4. **Infrastructure as a Ceiling**: Growth is constrained by macro-level proxy enablers such as smartphone penetration (~25%) and 4G coverage. Access cannot scale into deep rural areas without concurrent growth in affordability and infrastructure.
5. **Interoperability Catalyzes Usage**: The integration of M-Pesa into the national switch, and the planned EthioPay rollout, show that closed-loop systems are transitioning to open interoperable ecosystems, directly driving the crossover ratio above 1.0.
""")
print("Report written to reports/eda_summary.md")
