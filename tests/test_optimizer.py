import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pytest
from optimizer import optimize, load_cards, flat_card_baseline, wallet_size_curve

DATA = load_cards()
TYPICAL = {"groceries": 6000, "dining": 3600, "gas": 1800, "travel": 2000,
           "streaming": 300, "drugstore": 600, "online_shopping": 2400, "other": 6000}


def test_one_card_flat_spender_gets_2_percent():
    r = optimize({"other": 10000}, DATA, max_cards=1)
    assert r.net_rewards == pytest.approx(200)


def test_all_spend_is_allocated():
    r = optimize(TYPICAL, DATA, max_cards=3)
    for k, v in TYPICAL.items():
        assert sum(a.amount for a in r.allocations if a.category == k) == pytest.approx(v, abs=1)


def test_respects_wallet_limit():
    for m in (1, 2, 3):
        assert len(optimize(TYPICAL, DATA, max_cards=m).cards) <= m


def test_more_cards_never_worse():
    nets = [r.net_rewards for _, r in wallet_size_curve(TYPICAL, DATA, up_to=4)]
    assert all(b >= a - 0.01 for a, b in zip(nets, nets[1:]))


def test_beats_flat_baseline():
    assert optimize(TYPICAL, DATA, max_cards=3).net_rewards > flat_card_baseline(TYPICAL)


def test_grocery_cap_respected():
    r = optimize({"groceries": 12000}, DATA, max_cards=1, allowed_cards=["amex_bcp"])
    six = sum(a.amount for a in r.allocations if a.rate == 0.06)
    assert six == pytest.approx(6000)
    assert r.net_rewards == pytest.approx(6000 * 0.06 + 6000 * 0.01 - 95)


def test_annual_fee_card_skipped_when_not_worth_it():
    r = optimize({"groceries": 1000, "other": 5000}, DATA, max_cards=2)
    assert "Amex Blue Cash Preferred" not in r.cards


def test_hassle_cost_shrinks_wallet():
    big = optimize(TYPICAL, DATA, max_cards=4)
    small = optimize(TYPICAL, DATA, max_cards=4, hassle_cost_per_card=60)
    assert len(small.cards) <= len(big.cards)


def test_choose_one_card_picks_single_category():
    r = optimize(TYPICAL, DATA, max_cards=1, allowed_cards=["citi_custom_cash"])
    assert len({a.category for a in r.allocations if a.rate == 0.05}) == 1


def test_negative_spend_rejected():
    with pytest.raises(ValueError):
        optimize({"groceries": -5}, DATA)
