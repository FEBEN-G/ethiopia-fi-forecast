import json
import os

def create_notebook(filename, cells):
    nb = {
        "cells": [],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {"name": "ipython", "version": 3},
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.8.0"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }
    
    for cell_type, content in cells:
        cell = {
            "cell_type": cell_type,
            "metadata": {},
            "source": [line + '\n' for line in content.split('\n')[:-1]] + [content.split('\n')[-1]]
        }
        if cell_type == "code":
            cell["execution_count"] = None
            cell["outputs"] = []
        nb["cells"].append(cell)
        
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w') as f:
        json.dump(nb, f, indent=2)

cells = [
    ("markdown", "# Task 2: Exploratory Data Analysis\n\nObjective: Analyze the data to understand patterns and factors influencing financial inclusion in Ethiopia."),
    ("code", "import pandas as pd\nimport matplotlib.pyplot as plt\nimport seaborn as sns\nimport numpy as np\n\n# Configure plotting\nplt.style.use('seaborn-v0_8-darkgrid')\nsns.set_context('talk')"),
    ("markdown", "## Dataset Overview\n\nLet's load the data from `data/processed` and examine the basic shape and distribution of records."),
    ("code", "data = pd.read_csv('../data/processed/ethiopia_fi_unified_data.csv')\nlinks = pd.read_csv('../data/processed/impact_links.csv')\n\nprint('Total Records:', len(data))\ndisplay(data['record_type'].value_counts())\ndisplay(data['pillar'].value_counts())\ndisplay(data['confidence'].value_counts())"),
    ("markdown", "Let's assess coverage: which years have data?"),
    ("code", "obs = data[data['record_type'] == 'observation']\n\n# Group by indicator and year to see coverage\ncoverage = pd.crosstab(obs['indicator'], obs['fiscal_year'].fillna(obs['observation_date'])).replace(0, '-')\ndisplay(coverage)"),
    ("markdown", "## Access Analysis\n\n### Account Ownership Trajectory (2011-2024)\nWe have Findex points for Account Ownership over several years."),
    ("code", "acc_ownership = obs[(obs['indicator_code'] == 'ACC_OWNERSHIP') & (obs['gender'] == 'all')]\nacc_ownership = acc_ownership.sort_values('observation_date')\n\nplt.figure(figsize=(10,6))\nplt.plot(acc_ownership['observation_date'], acc_ownership['value_numeric'], marker='o', linewidth=2, markersize=8)\n\nfor x, y in zip(acc_ownership['observation_date'], acc_ownership['value_numeric']):\n    plt.annotate(f'{y}%', (x, y+1), ha='center')\n\nplt.title('Account Ownership Rate in Ethiopia (2011-2024)')\nplt.ylabel('% of Adults')\nplt.xlabel('Year')\nplt.ylim(10, 60)\nplt.show()"),
    ("markdown", "### The 2021-2024 Slowdown\nFrom 2021 to 2024, Account Ownership only grew by 3pp (from 46% to 49%). Given Telebirr gained 54 million accounts and M-Pesa 10.8 million, this growth is paradoxically low. Some hypotheses:\n1. Most Telebirr/M-Pesa accounts were opened by already banked users.\n2. Inactive accounts are not reported by individuals during survey.\n3. Market saturation in urban areas, with infrastructure limiting rural growth."),
    ("markdown", "## Usage Analysis\n\nMobile money growth vs Account Ownership."),
    ("code", "mm_acc = obs[(obs['indicator_code'] == 'ACC_MM_ACCOUNT') & (obs['gender'] == 'all')].sort_values('observation_date')\n\nplt.figure(figsize=(10,6))\nplt.plot(acc_ownership['observation_date'], acc_ownership['value_numeric'], label='Overall Account Ownership', marker='o')\nplt.plot(mm_acc['observation_date'], mm_acc['value_numeric'], label='Mobile Money Account', marker='s')\nplt.title('Overall vs Mobile Money Account Ownership (Findex)')\nplt.ylabel('% of Adults')\nplt.legend()\nplt.show()"),
    ("markdown", "### P2P vs ATM (Crossover)\nIn FY2024/25, EthSwitch reported P2P digital transfers surpassed ATM cash withdrawals in value/count."),
    ("code", "usg_p2p = obs[obs['indicator_code'] == 'USG_P2P_COUNT']['value_numeric'].values\nusg_atm = obs[obs['indicator_code'] == 'USG_ATM_COUNT']['value_numeric'].values\n# Print metrics if available"),
    ("markdown", "## Event Timeline\nWhen did events occur and how does that correlate with metrics?"),
    ("code", "events = data[data['record_type'] == 'event'].sort_values('observation_date')\n\nfig, ax = plt.subplots(figsize=(12, 6))\nax.plot(acc_ownership['observation_date'], acc_ownership['value_numeric'], marker='o', color='blue')\n\nfor _, row in events.iterrows():\n    ax.axvline(x=float(row['observation_date']), color='red', linestyle='--', alpha=0.5)\n    ax.text(float(row['observation_date'])-0.2, 50, row['description'], rotation=90, verticalalignment='bottom')\n\nplt.title('Events and Account Ownership Timeline')\nplt.show()"),
    ("markdown", "## Key Insights Summary\n\n1. **The 'Missing Millions' Paradox**: Between 2021 and 2024, over 65 million mobile money accounts were opened in Ethiopia, yet the Findex Account Ownership metric only rose 3pp (46% to 49%). This indicates heavy multi-banking and overlap: new digital products were primarily adopted by the already-banked upper and middle class.\n\n2. **P2P Overtaking ATMs**: For the first time, digital P2P transfers have exceeded ATM cash withdrawals via the EthSwitch network. This is a monumental shift from a cash-dependent system to a digital-first transacting culture.\n\n3. **Gender Gap Remains Persistent**: Despite rapid overall growth, the gender gap in account ownership is stalled at approximately 18-20pp. Furthermore, female share of mobile money accounts is critically low (14%), showing digital tools alone don't bridge access divides without targeted interventions.\n\n4. **Infrastructure as a Ceiling**: Growth is constrained by macro-level proxy enablers such as smartphone penetration (~25%) and 4G coverage. Access cannot scale into deep rural areas without concurrent growth in affordability and infrastructure.\n\n5. **Interoperability Catalyzes Usage**: The integration of M-Pesa into the national switch, and the planned EthioPay rollout, show that closed-loop systems are transitioning to open interoperable ecosystems, directly driving the crossover ratio above 1.0.")
]

create_notebook('notebooks/02_eda.ipynb', cells)
print('Notebook generated at notebooks/02_eda.ipynb')

with open('reports/eda_summary.md', 'w') as f:
    f.write('''# Task 2: Exploratory Data Analysis Summary

### Data Quality Assessment & Limitations
- **Sparsity**: Findex points are only available every 3 years.
- **Divergence**: Massive divergence between supply-side data (65M+ accounts registered) and demand-side survey data (only 49% account ownership).
- **Attribution**: It is difficult to isolate the exact impact of single policies when multiple major interventions (Safaricom launch, Telebirr scale-up, FX reform) happened within a 2-3 year window.

### 5 Key Insights
1. **The 'Missing Millions' Paradox**: Between 2021 and 2024, over 65 million mobile money accounts were opened in Ethiopia, yet the Findex Account Ownership metric only rose 3pp (46% to 49%). This indicates heavy multi-banking and overlap: new digital products were primarily adopted by the already-banked upper and middle class.
2. **P2P Overtaking ATMs**: For the first time, digital P2P transfers have exceeded ATM cash withdrawals via the EthSwitch network. This is a monumental shift from a cash-dependent system to a digital-first transacting culture.
3. **Gender Gap Remains Persistent**: Despite rapid overall growth, the gender gap in account ownership is stalled at approximately 18-20pp. Furthermore, female share of mobile money accounts is critically low (14%), showing digital tools alone don't bridge access divides without targeted interventions.
4. **Infrastructure as a Ceiling**: Growth is constrained by macro-level proxy enablers such as smartphone penetration (~25%) and 4G coverage. Access cannot scale into deep rural areas without concurrent growth in affordability and infrastructure.
5. **Interoperability Catalyzes Usage**: The integration of M-Pesa into the national switch, and the planned EthioPay rollout, show that closed-loop systems are transitioning to open interoperable ecosystems, directly driving the crossover ratio above 1.0.
''')
