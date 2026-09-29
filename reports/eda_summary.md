# Task 2: Exploratory Data Analysis Summary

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
