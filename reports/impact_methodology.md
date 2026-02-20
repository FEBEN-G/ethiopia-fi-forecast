# Task 3: Event Impact Modeling Methodology

## Abstract
This document traces the relationships between major national events and their estimated effect on Access and Usage metrics in Ethiopia.

## Mechanism & Assumptions
1. **Diminishing Returns on Access**: Because Ethiopia has structurally reached the 'easily accessible' half of the population (urban, employed, literate), further product launches yield reduced incremental Access. Event impacts on `ACC_OWNERSHIP` are scaled down by 0.35x compared to typical peer environments.
2. **Lag Effects**: Policy events (like Digital Lending frameworks) assume a 12-to-24 month lag before full maturity impact. Infrastructure (like 4G base stations) assumes 6-to-12 months.
3. **Usage Hypergrowth**: Because access has stabilized, Usage indicators (like P2P ratio, transaction volumes) exhibit high elasticity to interoperability events.

## Documented Matrices
The explicit mapping of `EVT_***` -> `INDICATOR_CODE` -> Magnitude has been outputted to `models/impact_matrix.csv`.
