# Data Enrichment Log

### Observations Added

1. **Bank Branches per 100,000 adults (`USG_BANK_BRANCHES`)**
   - Source: IMF FAS
   - Confidence: High
   - Collected by: Agent
   - Notes: Included to contrast legacy financial system access with the rapid expansion of digital networks.

2. **Smartphone Penetration Rate (`ACC_SMARTPHONE`)**
   - Source: GSMA Mobile Economy (Estimate)
   - Confidence: High
   - Collected by: Agent
   - Notes: Helps model usage scenarios, as smartphones are crucial for advanced digital payment adoption.

3. **Agents per 100,000 adults (`USG_AGENT_DENSITY`)**
   - Source: NBE / Operators (Estimates based on recent reports)
   - Confidence: Medium
   - Collected by: Agent
   - Notes: A strong enabler for the digital payment ecosystem, particularly cash-in/cash-out nodes.

### Events Added

1. **NBE Directive on Digital Lending (`EVT_DIGITAL_LEND`)**
   - Category: Policy
   - Source: NBE
   - Notes: Enabling micro-credit via mobile money has been shown to drastically improve product stickiness and activity rates.

2. **M-Pesa 25k Agent Expansion (`EVT_MPESA_AGENTS`)**
   - Category: Infrastructure
   - Source: Safaricom Ethiopia
   - Notes: Aggressive agent network rollout directly drives user acquisition and transacting capability.

### Impact Links Added

1. **Digital Lending effect on Mobile Money Activity**
   - Magnitude: +15%
   - Lag: 12 months
   - Basis: Literature (Kenya M-Shwari model)

2. **Agent Expansion effect on Crossover Ratio**
   - Magnitude: +0.2 ratio points
   - Lag: 6 months
   - Basis: Empirical
