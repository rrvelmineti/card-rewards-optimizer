# Decision log

### 1. Use an optimizer, not rules of thumb
**Options:** (a) "best card per category" rules, (b) try every combination, (c) mixed-integer optimization.
**Chosen:** (c).
**Why:** Rules break when caps run out or one card's choice affects another. In the sample run, the best single card (Amex Blue Cash Preferred) is *not* in the best 2-card wallet, which is proof that greedy picking fails. Trying every combination also gets slow as cards are added. An optimizer guarantees the best answer and scales.

### 2. Long-term value, not sign-up bonuses
**Why:** A $200 bonus is earned once, while the wallet is used for years. Including bonuses would recommend cards that win year one and lose afterwards. A "year one view" is a possible future feature.

### 3. Exclude rotating 5% categories
**Why:** They require quarterly activation and change every quarter, so any annual estimate would be a guess. Better to leave them out than present false precision.

### 4. Add a "hassle cost" per card
**Why:** In the sample, the 4th card adds only $24 a year. Most people would rather not manage another card for that. Letting users price their own simplicity makes the recommendation realistic rather than purely mathematical.

### 5. Model monthly and quarterly caps as annual caps
**Trade-off:** Simpler and accurate for steady spenders. It slightly overstates rewards for people with very uneven months. This is documented as a limitation.

### 6. Keep card data in JSON, separate from code
**Why:** Card terms change several times a year. Keeping the data separate means it can be updated without touching or retesting the logic.

### 7. Show the wallet-size curve, not just one answer
**Why:** The most useful insight is often *where returns flatten*. Showing value by number of cards lets users make their own trade-off.

### 8. SciPy (HiGHS) instead of PuLP
**Why:** SciPy is a standard, widely installed library with a fast built-in solver, so it adds no extra dependency.
