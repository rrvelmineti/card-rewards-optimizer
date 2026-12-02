# How I built this with AI

> Edit this page in your own words. Recruiters will ask you about it.

## Approach: requirements first, then AI
From earlier projects I learned that unstructured prompting sends AI-assisted builds in the wrong direction and wastes time. So this project followed a fixed order:

1. **Define the problem and user** ([requirements.md](requirements.md)) before any code.
2. **Research the market:** current cash back card structures, fees, caps and choose-one categories.
3. **Choose the method:** framed the problem as constrained optimization and recorded why in [decision_log.md](decision_log.md).
4. **Generate code with AI** module by module: data model, optimizer, tests, interface.
5. **Verify, don't trust:** wrote tests from the acceptance criteria and checked results by hand. For example, the grocery cap test checks $6,000 × 6% + $6,000 × 1% − $95 = $325.

## Where human judgment mattered
- Deciding what to leave out (sign-up bonuses, rotating categories) so results aren't falsely precise.
- Adding the hassle cost, because the mathematically best answer isn't always the one a person wants.
- Reading the results: spotting that the 4th card adds only $24 a year and that greedy picking would fail.

## What I'd do next
- A "year one" view including sign-up bonuses
- Uploading a bank statement CSV to estimate spending automatically
- Points valuation for travel cards
