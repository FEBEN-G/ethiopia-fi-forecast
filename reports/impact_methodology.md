# Task 3: Event Impact Modeling Methodology

## Abstract
This document traces the relationships between major national events and their estimated effect on Access and Usage metrics in Ethiopia. The matrix in `models/impact_matrix.csv` is **derived** from `data/processed/impact_links.csv` by `src/fi_models.build_impact_matrix()`; it is not typed in by hand.

## Mechanism & Assumptions
1. **Diminishing returns on access**: Because Ethiopia has structurally reached the 'easily accessible' half of the population (urban, employed, literate), further product launches yield reduced incremental Access. Event impacts on `ACC_OWNERSHIP` are scaled by a correction factor of **0.32x**, calibrated on the Telebirr launch: the impact link predicted +15 pp, while the mobile money account rate grew only +4.75 pp between the 2021 and 2024 Findex rounds.
2. **Lag effects**: Each impact link carries a `lag_months`; the effect ramps up linearly from the event date and is fully realised after the lag. Policy events carry 12-24 month lags, infrastructure and partnerships 3-6 months.
3. **Usage hypergrowth**: Because access has stabilised, Usage indicators (P2P counts, active users) are left at their literature/empirical magnitudes (correction factor 1.0).

## Derived Matrix
| event_name | event_date | indicator_effect | impact_estimate | correction_factor | adjusted_estimate | lag_months | evidence_basis |
|---|---|---|---|---|---|---|---|
| Telebirr Launch | 2021-05-17 | ACC_OWNERSHIP | 15.0 | 0.32 | 4.8 | 12.0 | literature |
| Telebirr Launch | 2021-05-17 | USG_P2P_COUNT | 25.0 | 1.0 | 25.0 | 6.0 | empirical |
| Safaricom Ethiopia Commercial Launch | 2022-08-01 | ACC_4G_COV | 15.0 | 1.0 | 15.0 | 12.0 | empirical |
| Safaricom Ethiopia Commercial Launch | 2022-08-01 | AFF_DATA_INCOME | -20.0 | 1.0 | -20.0 | 12.0 | literature |
| M-Pesa Ethiopia Launch | 2023-08-01 | ACC_MM_ACCOUNT | 5.0 | 1.0 | 5.0 | 6.0 | theoretical |
| Fayda Digital ID Program Rollout | 2024-01-01 | ACC_OWNERSHIP | 10.0 | 0.32 | 3.2 | 24.0 | literature |
| Fayda Digital ID Program Rollout | 2024-01-01 | GEN_GAP_ACC | -5.0 | 1.0 | -5.0 | 24.0 | literature |
| Foreign Exchange Liberalization | 2024-07-29 | AFF_DATA_INCOME | 30.0 | 1.0 | 30.0 | 3.0 | empirical |
| NBE Directive on Digital Lending | 2024-12-31 | USG_MPESA_ACTIVE | 15.0 | 1.0 | 15.0 | 12.0 | literature |
| M-Pesa 25k Agent Expansion | 2024-12-31 | USG_CROSSOVER | 0.2 | 1.0 | 0.2 | 6.0 | empirical |
| M-Pesa EthSwitch Integration | 2025-10-27 | USG_MPESA_ACTIVE | 15.0 | 1.0 | 15.0 | 3.0 | literature |
| M-Pesa EthSwitch Integration | 2025-10-27 | USG_P2P_COUNT | 10.0 | 1.0 | 10.0 | 3.0 | literature |
| Safaricom Ethiopia Price Increase | 2025-12-15 | AFF_DATA_INCOME | 10.0 | 1.0 | 10.0 | 1.0 | empirical |
| EthioPay Instant Payment System Launch | 2025-12-18 | USG_P2P_COUNT | 15.0 | 1.0 | 15.0 | 6.0 | literature |

Unquantified links (no `impact_estimate`) are excluded from the matrix.
