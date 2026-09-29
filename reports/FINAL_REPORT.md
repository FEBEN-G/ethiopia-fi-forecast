# 🇪🇹 Beyond the 'Missing Millions': Ethiopia’s Path to True Financial Inclusion

Ethiopia is undergoing a digital financial revolution, but the numbers tell a complex story. With a population of over 120 million, the push for financial inclusion has been a cornerstone of the national agenda, most notably in the National Financial Inclusion Strategy (NFIS-II), which ambitiously targets 70% account ownership by 2025.

But are we on track? I analyzed historical data, recent telecom disruptions, and national directives to forecast Ethiopia's financial inclusion trajectory from 2025-2027.

## The Growth Paradox

Between 2021 and 2024, the Ethiopian market witnessed an explosion in digital financial services. Telebirr amassed over 54 million users, and Safaricom’s M-Pesa entry added another ~11 million accounts. On paper, it looks like a solved problem.

However, against this backdrop of 65 million+ new accounts, the World Bank’s Findex indicator for Account Ownership barely budged, moving from 46% (in 2021) to an estimated 49% (in 2024).

**The Insight**: **Heavy Overlap and Multi-Banking.** The rapid adoption of new digital wallets was heavily skewed toward urban, already-banked individuals adopting secondary accounts for convenience. The deeply rural, unbanked populations remained largely excluded due to fundamental infrastructure gaps—namely smartphone affordabilty (~25% penetration) and 4G coverage.

## P2P: The Tipping Point

While access growth has hit a ceiling, _usage_ is accelerating wildly. For the first time in Ethiopia's history, peer-to-peer (P2P) digital transfers have surpassed ATM cash withdrawals in both count and value across the EthSwitch network. The crossover ratio (Digital P2P / ATM Cash) is a historic milestone, signifying a monumental shift from a cash-dependent ecosystem to a digital-first transacting culture. Our model projects this Usage metric to reach roughly 48% of adults by 2027 under the base scenario, and to cross 50% only in the optimistic case (52%).

## The 2025-2027 Forecasts

Our event-augmented models incorporate the lagging effects of major structural events:

1. **The Telecommunications Liberalization** (Safaricom Entry).
2. **NBE Digital Lending Directives** (Driving account stickiness).
3. **The Fayda Digital ID Rollout** (Lowering KYC barriers).

The base trend is a logistic S-curve fitted to the four Findex rounds (2014-2024). It saturates at a ceiling of about **51%**: the share of adults reachable with today's products and infrastructure. Event impacts are layered on top, scaled by a correction factor of 0.32 that we calibrated on the Telebirr launch (predicted +15pp vs. a realised +4.75pp in mobile money accounts).

Under our **Base Scenario**, Account Ownership reaches **50.6% in 2025** and only **51.3% by 2027**. The NFIS-II target of 70% by 2025 is mathematically out of reach under current operational speeds.

Even the **Optimistic Scenario**, which assumes the **Fayda Digital ID** delivers its full peer-country impact (+5.5pp), reaches only **55.8% by 2027** and does not break the 60% mark. Fayda remains the single largest lever: it acts as the ultimate enabler, side-stepping the commercial limitations that prevent telecoms and banks from building physical branches in rural areas out of profitability concerns. But the forecast makes clear that a digital ID alone does not lift the infrastructure ceiling; it must be paired with affordability and rural connectivity gains.

Full scenario tables and the method are in [`forecast_interpretation.md`](forecast_interpretation.md); every number is reproducible by running `python src/generate_forecasts.py`.

## Downside Risks

However, the macroeconomic environment remains fraught. Following the recent FX liberalization, inflation poses a severe downside risk. If median balances drop significantly due to inflation, users may revert to transacting in cash simply to avoid digital fees, reversing the hard-won gains in digital usage.

## Conclusion

Ethiopia has successfully built the rails for digital finance, and the urban population is utilizing it heavily. However, bridging the final gap to the unbanked requires less focus on registering new secondary accounts and more on foundational enablers: cheaper devices, interoperable payments (like EthioPay), and the ubiquitous rollout of the Fayda ID.
