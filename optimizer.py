"""Credit card rewards optimizer.

Chooses which cards to hold (up to a limit) and which card to use for each
spending category, maximizing yearly cash back minus annual fees and an
optional "hassle cost" per card. Formulated as a mixed-integer linear program
(MILP) and solved with SciPy's HiGHS solver.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

DATA_PATH = Path(__file__).parent / "data" / "cards.json"


def load_cards(path: str | Path = DATA_PATH) -> dict:
    with open(path) as f:
        return json.load(f)


@dataclass
class Allocation:
    category: str
    card: str
    amount: float
    rate: float

    @property
    def rewards(self) -> float:
        return self.amount * self.rate


@dataclass
class Result:
    cards: list[str]
    allocations: list[Allocation]
    gross_rewards: float
    annual_fees: float
    hassle_cost: float
    chosen_categories: dict[str, str] = field(default_factory=dict)

    @property
    def net_rewards(self) -> float:
        return self.gross_rewards - self.annual_fees

    @property
    def objective(self) -> float:
        return self.net_rewards - self.hassle_cost


def optimize(
    annual_spend: dict[str, float],
    data: dict | None = None,
    max_cards: int = 3,
    hassle_cost_per_card: float = 0.0,
    allowed_cards: list[str] | None = None,
    required_cards: list[str] | None = None,
) -> Result:
    """Solve for the best card portfolio.

    annual_spend: dollars per year by category (categories missing = 0).
    max_cards: maximum number of cards the user is willing to carry.
    hassle_cost_per_card: dollars/year the user would pay to avoid one more card.
    allowed_cards / required_cards: optional card id filters.
    """
    data = data or load_cards()
    cats = data["categories"]
    spend = {k: float(annual_spend.get(k, 0) or 0) for k in cats}
    for k, v in spend.items():
        if v < 0:
            raise ValueError(f"Spend for {k} cannot be negative")
    cards = [c for c in data["cards"] if allowed_cards is None or c["id"] in allowed_cards]
    required = set(required_cards or [])
    if not cards:
        raise ValueError("No cards available to choose from")
    if max_cards < 1:
        raise ValueError("max_cards must be at least 1")

    # ---- build variable index -------------------------------------------
    var_names, obj, lb, ub, integ = [], [], [], [], []

    def add_var(name, cost, upper, integer=False):
        var_names.append(name)
        obj.append(cost)
        lb.append(0.0)
        ub.append(upper)
        integ.append(1 if integer else 0)
        return len(var_names) - 1

    y, base_v, bonus_v, choice_v = {}, {}, {}, {}
    for c in cards:
        cid = c["id"]
        # minimize negative profit; fee + hassle are costs
        y[cid] = add_var(("y", cid), c["annual_fee"] + hassle_cost_per_card, 1.0, True)
        for k in cats:
            base_v[cid, k] = add_var(("base", cid, k), -c["base_rate"], np.inf)
        for j, b in enumerate(c.get("bonuses", [])):
            for k in b["categories"]:
                bonus_v[cid, j, k] = add_var(("bonus", cid, j, k), -b["rate"], np.inf)
                if b.get("choose_one"):
                    choice_v[cid, j, k] = add_var(("choice", cid, j, k), 0.0, 1.0, True)

    n = len(var_names)
    rows, lo, hi = [], [], []

    def add_row(coefs: dict[int, float], low, high):
        r = np.zeros(n)
        for i, v in coefs.items():
            r[i] += v
        rows.append(r); lo.append(low); hi.append(high)

    # 1) every dollar of spend lands on exactly one card
    for k in cats:
        coefs = {base_v[c["id"], k]: 1.0 for c in cards}
        for (cid, j, kk), i in bonus_v.items():
            if kk == k:
                coefs[i] = 1.0
        add_row(coefs, spend[k], spend[k])

    # 2) only use cards you hold
    for c in cards:
        cid = c["id"]
        for k in cats:
            coefs = {base_v[cid, k]: 1.0, y[cid]: -spend[k]}
            for (ccid, j, kk), i in bonus_v.items():
                if ccid == cid and kk == k:
                    coefs[i] = 1.0
            add_row(coefs, -np.inf, 0.0)

    # 3) spending caps (per bonus, or shared cap groups)
    for c in cards:
        cid = c["id"]
        for j, b in enumerate(c.get("bonuses", [])):
            if "annual_cap" in b:
                add_row({bonus_v[cid, j, k]: 1.0 for k in b["categories"]}, -np.inf, b["annual_cap"])
        for g, cap in c.get("cap_groups", {}).items():
            coefs = {}
            for j, b in enumerate(c.get("bonuses", [])):
                if b.get("cap_group") == g:
                    for k in b["categories"]:
                        coefs[bonus_v[cid, j, k]] = 1.0
            add_row(coefs, -np.inf, cap)

    # 4) "choose one category" bonuses
    for c in cards:
        cid = c["id"]
        for j, b in enumerate(c.get("bonuses", [])):
            if b.get("choose_one"):
                add_row({choice_v[cid, j, k]: 1.0 for k in b["categories"]}, -np.inf, 1.0)
                for k in b["categories"]:
                    add_row({bonus_v[cid, j, k]: 1.0, choice_v[cid, j, k]: -spend[k]}, -np.inf, 0.0)

    # 5) wallet size limit and required cards
    add_row({y[c["id"]]: 1.0 for c in cards}, 0, max_cards)
    for cid in required:
        if cid in y:
            add_row({y[cid]: 1.0}, 1.0, 1.0)

    res = milp(
        c=np.array(obj),
        constraints=LinearConstraint(np.array(rows), lo, hi),
        integrality=np.array(integ),
        bounds=Bounds(lb, ub),
    )
    if not res.success:
        raise RuntimeError(f"Optimization failed: {res.message}")
    x = res.x

    # ---- decode -----------------------------------------------------------
    names = {c["id"]: c["name"] for c in cards}
    held = [c for c in cards if x[y[c["id"]]] > 0.5]
    allocations, chosen = [], {}
    for c in held:
        cid = c["id"]
        for j, b in enumerate(c.get("bonuses", [])):
            for k in b["categories"]:
                amt = x[bonus_v[cid, j, k]]
                if amt > 0.5:
                    allocations.append(Allocation(k, names[cid], round(amt, 2), b["rate"]))
                if b.get("choose_one") and x[choice_v[cid, j, k]] > 0.5:
                    chosen[names[cid]] = k
        for k in cats:
            amt = x[base_v[cid, k]]
            if amt > 0.5:
                allocations.append(Allocation(k, names[cid], round(amt, 2), c["base_rate"]))
    allocations.sort(key=lambda a: (cats.index(a.category), -a.rate))
    gross = sum(a.rewards for a in allocations)
    fees = sum(c["annual_fee"] for c in held)
    return Result(
        cards=[names[c["id"]] for c in held],
        allocations=allocations,
        gross_rewards=round(gross, 2),
        annual_fees=fees,
        hassle_cost=hassle_cost_per_card * len(held),
        chosen_categories=chosen,
    )


def wallet_size_curve(annual_spend, data=None, up_to=4, **kw) -> list[tuple[int, Result]]:
    """Best result for each wallet size 1..up_to - shows diminishing returns."""
    return [(m, optimize(annual_spend, data, max_cards=m, **kw)) for m in range(1, up_to + 1)]


def flat_card_baseline(annual_spend, rate=0.02) -> float:
    """What a single no-fee flat-rate card would earn."""
    return round(sum(annual_spend.values()) * rate, 2)
