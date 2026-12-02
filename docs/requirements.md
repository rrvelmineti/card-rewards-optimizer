# Requirements (written before development)

## Problem
People with several credit card options don't know which combination gives them the most value, or which card to use for each purchase. Comparison sites rank cards one at a time, but the real value depends on how cards work **together** with *your* spending.

## Target user
Someone who pays their balance in full every month, spends across everyday categories, and wants to maximize cash back without managing more cards than necessary.

## User stories
1. As a user, I enter my monthly spending by category so the recommendation reflects my habits.
2. As a user, I set the most cards I'm willing to carry.
3. As a user, I can say how much I value simplicity, so the tool doesn't push an extra card for a few dollars.
4. As a user, I see which card to use for each category, including what happens when a bonus cap is reached.
5. As a user, I see how much better the recommendation is than a single flat 2% card.
6. As a user, I see whether adding one more card is worth it.

## Rules the model must respect
- Annual fees reduce value.
- Bonus categories can have spending caps, and some caps are shared across categories.
- Some cards let you choose one bonus category.
- All spending must be assigned to a card that's held.

## Out of scope (v1)
- Sign-up bonuses and first-year fee waivers
- Rotating quarterly categories
- Points and miles valuation
- Credit score and approval odds

## Acceptance criteria
- With one card and only general spending, the result is a 2% card.
- Spending caps are never exceeded.
- Allowing more cards never lowers the result.
- The recommendation beats the flat 2% baseline for typical mixed spending.
- A fee card is skipped when its bonus doesn't cover the fee.
- These are enforced by the automated tests in `tests/`.
