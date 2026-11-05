"""Streamlit front end for the card rewards optimizer.  Run: streamlit run app.py"""
import pandas as pd
import streamlit as st

from optimizer import flat_card_baseline, load_cards, optimize, wallet_size_curve

st.set_page_config(page_title="Card Rewards Optimizer", page_icon="💳", layout="wide")
DATA = load_cards()
LABELS = {"groceries": "Groceries", "dining": "Dining", "gas": "Gas", "travel": "Travel",
          "streaming": "Streaming", "drugstore": "Drugstore", "online_shopping": "Online shopping",
          "other": "Everything else"}
DEFAULTS = {"groceries": 500, "dining": 300, "gas": 150, "travel": 170, "streaming": 25,
            "drugstore": 50, "online_shopping": 200, "other": 500}

st.title("💳 Card Rewards Optimizer")
st.caption("Tell it how you spend. It tells you which cards to carry and which card to use where.")

with st.sidebar:
    st.header("Your monthly spending")
    monthly = {k: st.number_input(LABELS[k], min_value=0, value=v, step=25) for k, v in DEFAULTS.items()}
    st.header("Your preferences")
    max_cards = st.slider("Most cards I'm willing to carry", 1, 5, 3)
    hassle = st.number_input("Hassle cost per card ($/year)", 0, 200, 0, step=10,
                             help="How much a year would you pay to avoid managing one more card? "
                                  "Higher values favour a simpler wallet.")
    names = {c["id"]: c["name"] for c in DATA["cards"]}
    allowed = st.multiselect("Cards to consider", list(names), default=list(names),
                             format_func=names.get)

annual = {k: v * 12 for k, v in monthly.items()}
if sum(annual.values()) == 0:
    st.info("Enter some spending in the sidebar to get started.")
    st.stop()
if not allowed:
    st.warning("Select at least one card.")
    st.stop()

result = optimize(annual, DATA, max_cards=max_cards, hassle_cost_per_card=hassle, allowed_cards=allowed)
baseline = flat_card_baseline(annual)

c1, c2, c3 = st.columns(3)
c1.metric("Net cash back per year", f"${result.net_rewards:,.0f}",
          f"{result.net_rewards - baseline:+,.0f} vs one flat 2% card")
c2.metric("Annual fees", f"${result.annual_fees:,.0f}")
c3.metric("Cards to carry", len(result.cards))

st.subheader("Your wallet")
for name in result.cards:
    extra = f" — set its bonus category to **{LABELS[result.chosen_categories[name]]}**" \
        if name in result.chosen_categories else ""
    st.markdown(f"- **{name}**{extra}")

st.subheader("Which card to use for what")
rows = [{"Category": LABELS[a.category], "Card": a.card, "Yearly spend": a.amount,
         "Rate": a.rate, "Cash back": a.rewards} for a in result.allocations]
st.dataframe(pd.DataFrame(rows).style.format({"Yearly spend": "${:,.0f}", "Rate": "{:.1%}",
                                              "Cash back": "${:,.0f}"}),
             hide_index=True, use_container_width=True)
st.caption("A category can appear twice when a bonus cap runs out and the rest moves to another card.")

st.subheader("Is another card worth it?")
curve = wallet_size_curve(annual, DATA, up_to=5, hassle_cost_per_card=hassle, allowed_cards=allowed)
df = pd.DataFrame({"Cards": [m for m, _ in curve], "Net cash back": [r.net_rewards for _, r in curve]})
df["Gain from this card"] = df["Net cash back"].diff().fillna(df["Net cash back"] - baseline)
st.bar_chart(df.set_index("Cards")["Net cash back"])
st.dataframe(df.style.format({"Net cash back": "${:,.0f}", "Gain from this card": "${:+,.0f}"}),
             hide_index=True)
st.caption("Watch for diminishing returns: after a point, each extra card adds little and costs you attention.")

with st.expander("About the data and assumptions"):
    st.write(DATA["_note"])
    st.write("Caps are modeled per year, assuming steady monthly spending. Rotating quarterly "
             "categories are excluded because they need activation and change every quarter.")
