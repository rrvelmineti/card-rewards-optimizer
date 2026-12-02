# 💳 Card Rewards Optimizer

**Which credit cards should I carry, and which one should I use for each purchase?**

Most people either carry one flat 2% card and leave money on the table, or collect cards and still use the wrong one at checkout. This project treats card selection as what it really is: a **constrained optimization problem**. You enter your monthly spending, how many cards you're willing to carry, and how much you value simplicity. The app returns the best wallet, which card to use for each category, and how much each additional card is actually worth.

> **Update:** this project is being rebuilt as **Rewards Advisor** in [`rrvelmineti/ai-portfolio`](https://github.com/rrvelmineti/ai-portfolio/tree/main/products/rewards-advisor): a tested rules engine for 25 cards with a source URL and date for every term, then an AI advisor. This repository stays as the original wallet optimiser.

> Built as a decision-science portfolio project, developed with AI assistance using a requirements-first approach. See [How I built this with AI](docs/ai_development_process.md).

## Sample result

For a household spending about $22,700 a year (groceries $6,000, dining $3,600, everything else spread across gas, travel, streaming, drugstores and online shopping):

| Wallet | Cards | Net cash back / year |
|---|---|---|
| Baseline | One flat 2% card | $454 |
| 1 card | Amex Blue Cash Preferred | $483 |
| 2 cards | Citi Double Cash + Citi Custom Cash (groceries) | $634 |
| **3 cards** | **Wells Fargo Active Cash + Amex Blue Cash Preferred + Citi Custom Cash (dining)** | **$737** |
| 4 cards | adds Amex Blue Cash Everyday | $761 |

**Takeaways**
- The right three cards earn **$283 more per year (+62%)** than a single 2% card.
- The 4th card adds only **$24 a year**. For most people that isn't worth the extra card to manage, which is why the app includes a *hassle cost* setting.
- The best 1-card answer (a $95-fee card) is **not** part of the best 2-card answer. Choices interact, so picking cards one at a time ("greedy") gives the wrong result. This is why the project uses an optimizer.

## What it decides

**Inputs**
- Monthly spending across 8 categories
- Maximum number of cards to carry
- Hassle cost per card (dollars per year you'd pay to avoid one more card)
- Which cards to consider

**Outputs**
- The best set of cards, and which bonus category to choose on cards that let you pick
- Which card to use for each category, including what happens when a bonus cap runs out
- Net cash back after annual fees, compared with a single flat 2% card
- A wallet-size curve showing the marginal value of each additional card

## How it works

The problem is formulated as a **mixed-integer linear program (MILP)** and solved with SciPy's HiGHS solver.

- **Decisions:** which cards to hold (yes/no), how much of each category's spend goes to each card, and which category to pick on "choose-one" cards.
- **Objective:** maximize cash back − annual fees − hassle cost.
- **Constraints:**
  - every dollar of spending is assigned to exactly one card
  - you can only use cards you hold
  - bonus spending caps, including caps shared across categories
  - only one category can be chosen on choose-one cards
  - wallet size limit

Card data lives in [`data/cards.json`](data/cards.json), separate from the code, so rates can be updated without touching any logic.

## Key decisions and trade-offs

There's a full write-up in [docs/decision_log.md](docs/decision_log.md). In short:
- **Optimizer over brute force or greedy rules.** Shared caps and choose-one categories make simple rules give wrong answers.
- **Long-term value over sign-up bonuses.** Bonuses are one-time and would distort which wallet is best to keep.
- **Rotating 5% categories excluded.** They need quarterly activation and change unpredictably.
- **Hassle cost included.** People value simplicity, and the model should too.

## Limitations

- Card terms are sample data compiled in November 2026 and change often, so verify them on the issuer's site.
- Monthly caps are modeled as annual caps, which assumes steady spending.
- It doesn't account for credit approval odds, APR, or the value of points from travel cards.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
python -m pytest -q
```

## Project structure

```
app.py                  Streamlit interface
optimizer.py            MILP model: build, solve, decode
data/cards.json         Card reward structures (editable)
tests/                  10 tests covering caps, fees, wallet limits, edge cases
docs/requirements.md    Problem definition and requirements, written before coding
docs/decision_log.md    Why each design choice was made
docs/ai_development_process.md   How AI was used and checked
```
