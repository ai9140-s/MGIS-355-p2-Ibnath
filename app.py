import json

import altair as alt
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Discount popup targeting", layout="wide")

TEAL = "#0F766E"
TEAL_LIGHT = "#CCE7E3"
GRAY = "#9CA3AF"
INK = "#1F2937"

st.markdown(
    f"""
    <style>
      .block-container {{padding-top: 2rem;}}
      .hero {{border-bottom: 1px solid #E5E7EB; padding: 4px 0 14px 0; margin-bottom: 12px;}}
      .hero h1 {{font-size: 1.6rem; font-weight: 600; margin: 0 0 4px 0; color: {INK};}}
      .hero p {{margin: 0; color: #4B5563;}}
      .card {{border: 1px solid #E5E7EB; border-radius: 12px; padding: 14px 16px; background: #FFFFFF; height: 100%;}}
      .card .label {{font-size: 0.8rem; color: #6B7280;}}
      .card .value {{font-size: 1.6rem; font-weight: 600; color: {INK}; margin-top: 2px;}}
      .card .sub {{font-size: 0.85rem; color: #6B7280;}}
      .pill {{display: inline-block; padding: 4px 12px; border-radius: 999px; font-weight: 600; font-size: 0.95rem;}}
      .pill.go {{background: {TEAL}; color: white;}}
      .pill.stop {{background: #E5E7EB; color: {INK};}}
      .track {{position: relative; height: 16px; background: #E5E7EB; border-radius: 999px; margin: 26px 0 6px 0;}}
      .fill {{position: absolute; left: 0; top: 0; height: 16px; border-radius: 999px;}}
      .cut {{position: absolute; top: -8px; width: 2px; height: 32px; background: {INK};}}
      .cutlabel {{position: absolute; top: -26px; font-size: 0.75rem; color: {INK}; transform: translateX(-50%); white-space: nowrap;}}
      .scale {{display: flex; justify-content: space-between; font-size: 0.75rem; color: #6B7280;}}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_model():
    return joblib.load("model.joblib")


@st.cache_data
def load_meta():
    with open("app_meta.json") as f:
        return json.load(f)


@st.cache_data
def load_test_predictions():
    return pd.read_csv("data/test_predictions.csv")


model = load_model()
meta = load_meta()
preds = load_test_predictions()

THRESHOLD = meta["threshold"]
SAVE = meta["save_value"]
DISC = meta["discount_cost"]
BUDGET = meta["budget"]
FINAL = meta["final_model"]
VISITOR_LABELS = {"New_Visitor": "New visitor", "Returning_Visitor": "Returning visitor", "Other": "Other"}


def card(label, value, sub=""):
    st.markdown(f'<div class="card"><div class="label">{label}</div><div class="value">{value}</div>'
                f'<div class="sub">{sub}</div></div>', unsafe_allow_html=True)


# ---------------- Header ----------------
st.markdown(
    f'<div class="hero"><h1>Who should get the discount popup?</h1>'
    f"<p>For an online store's <b>marketing manager</b> deciding, one visit at a time, whether to show a discount popup "
    f"mid-visit, when popups are capped at about {BUDGET:.0%} of visitors.</p></div>",
    unsafe_allow_html=True,
)
with st.expander("Framing: decision, decider, pivot, metric, threshold"):
    st.markdown(
        f"- **Decision:** show this visitor the discount popup, or not.\n"
        f"- **Decider:** the marketing manager (applied automatically on every visit).\n"
        f"- **Pivot:** if the {BUDGET:.0%} popup cap is removed, a popup for everyone beats this model.\n"
        f"- **Metric:** dollars: +${SAVE} per popup that reaches a would-be leaver, −${DISC} per popup to a would-be buyer.\n"
        f"- **Threshold:** show the popup if P(buy) < {THRESHOLD:.3f}, the cutoff {BUDGET:.0%} of training visitors fall under."
    )

# ---------------- Sidebar inputs ----------------
ch = meta["choices"]
rg = meta["ranges"]
with st.sidebar:
    st.header("Visit to score")
    st.caption("Only values the model was trained on can be entered.")

    st.subheader("About the visitor")
    visitor = st.selectbox("Visitor type", ch["VisitorType"], index=ch["VisitorType"].index("Returning_Visitor"),
                           format_func=lambda v: VISITOR_LABELS.get(v, v))
    traffic = st.selectbox("Traffic source code", ch["TrafficType"], index=ch["TrafficType"].index("2"))
    region = st.selectbox("Region code", ch["Region"], index=0)
    browser = st.selectbox("Browser code", ch["Browser"], index=ch["Browser"].index("2"))
    os_ = st.selectbox("Operating system code", ch["OperatingSystems"], index=ch["OperatingSystems"].index("2"))
    weekend = st.selectbox("Weekend?", ch["Weekend"], index=0, format_func=lambda v: "Yes" if v == "True" else "No")
    special = st.slider("Closeness to a special day", 0.0, 1.0, 0.0, 0.2, help="0 = no holiday near, 1 = the day itself")

    st.subheader("What they've done so far")

    def num(label, col, default, step=1):
        lo, hi = int(rg[col][0]), int(round(rg[col][1]))
        return st.number_input(label, min_value=lo, max_value=hi, value=int(min(max(default, lo), hi)), step=int(step))

    product = num("Product pages viewed", "ProductRelated", 20)
    product_dur = num("Seconds on product pages", "ProductRelated_Duration", 600, 30.0)
    admin = num("Account/admin pages viewed", "Administrative", 2)
    admin_dur = num("Seconds on account/admin pages", "Administrative_Duration", 60, 10.0)
    info = num("Info pages viewed", "Informational", 0)
    info_dur = num("Seconds on info pages", "Informational_Duration", 0, 10.0)
    bounce = st.slider("Bounce rate of pages seen", 0.0, float(rg["BounceRates"][1]), 0.01, 0.005, format="%.3f")
    exit_ = st.slider("Exit rate of pages seen", 0.0, float(rg["ExitRates"][1]), 0.03, 0.005, format="%.3f")

row = pd.DataFrame([{
    "VisitorType": visitor, "OperatingSystems": os_, "Browser": browser, "Region": region,
    "TrafficType": traffic, "Weekend": weekend,
    "Administrative": admin, "Administrative_Duration": admin_dur,
    "Informational": info, "Informational_Duration": info_dur,
    "ProductRelated": product, "ProductRelated_Duration": product_dur,
    "BounceRates": bounce, "ExitRates": exit_, "SpecialDay": special,
}])
p = float(model.predict_proba(row)[0, 1])
show = p < THRESHOLD

tab_predict, tab_good, tab_limits = st.tabs(["Predict a visit", "How good is this?", "When not to trust it"])

# ---------------- Prediction view ----------------
with tab_predict:
    st.caption("Change the visit in the sidebar on the left.")
    c1, c2 = st.columns([1, 1])
    with c1:
        card("Chance this visitor buys without a popup", f"{p:.1%}", f"Cutoff: {THRESHOLD:.1%}")
    with c2:
        pill = '<span class="pill go">Show the popup</span>' if show else '<span class="pill stop">No popup</span>'
        card("Action", pill, "Below the cutoff → popup" if show else "At or above the cutoff → save the popup")

    scale_max = 0.5
    fill_pct = min(p, scale_max) / scale_max * 100
    cut_pct = THRESHOLD / scale_max * 100
    fill_color = TEAL if show else GRAY
    st.markdown(
        f'<div class="track"><div class="fill" style="width:{fill_pct:.1f}%; background:{fill_color};"></div>'
        f'<div class="cut" style="left:{cut_pct:.1f}%;"></div>'
        f'<div class="cutlabel" style="left:{cut_pct:.1f}%;">cutoff {THRESHOLD:.1%}</div></div>'
        f'<div class="scale"><span>0%</span><span>10%</span><span>20%</span><span>30%</span><span>40%</span>'
        f'<span>50%+</span></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    if show:
        st.success(
            f"This visitor's chance of buying ({p:.1%}) is below the cutoff of {THRESHOLD:.1%}, so they are among the "
            f"visitors least likely to buy on their own. Show the popup: if it saves the sale, it is worth about ${SAVE}."
        )
    else:
        st.info(
            f"This visitor's chance of buying ({p:.1%}) is at or above the cutoff of {THRESHOLD:.1%}. Save the popup for "
            f"a visitor more likely to leave; giving this one a discount risks about ${DISC} on a sale that may happen anyway."
        )
    if visitor == "Other":
        st.warning("Only 1 'Other' visitor was in the training months, so treat this prediction with extra caution.")

# ---------------- How good is this ----------------
with tab_good:
    res = pd.DataFrame(meta["results"]).set_index("model")
    v_model = res.loc[FINAL, "value_$"]
    v_base = res.loc["Baseline (visitor type)", "value_$"]

    st.subheader("Model vs. baselines on the test months (Nov–Dec, never seen in training)")
    k1, k2, k3 = st.columns(3)
    with k1:
        card(f"{FINAL}", f"${v_model:,.0f}", f"value of {BUDGET:.0%} popups")
    with k2:
        card("Best simple rule (visitor type)", f"${v_base:,.0f}", "same number of popups")
    with k3:
        card("Model's gain", f"+${v_model - v_base:,.0f}", f"{(v_model - v_base) / v_base:.0%} more than the rule")

    st.write("")
    bars = res.reset_index()[["model", "value_$"]].rename(columns={"value_$": "value"})
    bars["is_final"] = bars["model"] == FINAL
    bar_chart = alt.Chart(bars).mark_bar(cornerRadiusEnd=4, height=26).encode(
        x=alt.X("value:Q", title="Value of popups on test months ($)", axis=alt.Axis(format="$,.0f")),
        y=alt.Y("model:N", sort="-x", title=None, axis=alt.Axis(labelLimit=320, labelFontSize=12)),
        color=alt.condition(alt.datum.is_final, alt.value(TEAL), alt.value(TEAL_LIGHT)),
        tooltip=[alt.Tooltip("model:N", title="Model"), alt.Tooltip("value:Q", title="Value", format="$,.0f")],
    )
    labels = bar_chart.mark_text(align="left", dx=6).encode(text=alt.Text("value:Q", format="$,.0f"), color=alt.value(INK))
    st.altair_chart((bar_chart + labels).properties(height=200), width="stretch")

    st.markdown(
        f"**In words:** with the same number of popups, the {FINAL.lower()} model is worth "
        f"**${v_model - v_base:,.0f} more** than the visitor-type rule over the two test months "
        f"({(v_model - v_base) / v_base:.0%} more), because it gives far fewer discounts to people who would have bought anyway."
    )
    with st.expander("Full table (AUC, leavers reached, buyers discounted)"):
        show_res = res[["leavers_reached", "buyers_reached", "value_$", "test_AUC", "train_AUC"]].rename(columns={
            "leavers_reached": "Leavers reached", "buyers_reached": "Buyers given a discount",
            "value_$": "Value ($)", "test_AUC": "Test AUC", "train_AUC": "Train AUC"})
        show_res.index.name = None
        st.dataframe(show_res.style.format({"Leavers reached": "{:,.0f}", "Buyers given a discount": "{:,.0f}",
                                            "Value ($)": "${:,.0f}", "Test AUC": "{:.3f}", "Train AUC": "{:.3f}"}),
                     width="stretch")
        st.caption(f"Each model gives the popup to the {BUDGET:.0%} of test visitors least likely to buy. "
                   f"Value = ${SAVE} per leaver reached − ${DISC} per buyer reached. The dummy row is popups at random.")

    st.divider()
    st.subheader("Move the cutoff and watch the trade")
    t = st.slider("Show the popup if the chance of buying is below:", 0.010, 0.400, float(THRESHOLD), 0.001,
                  format="%.3f")
    y = preds["y"].to_numpy()
    probs = preds["p"].to_numpy()
    pop = probs < t
    tp_leaver = int(((pop) & (y == 0)).sum())
    fp_buyer = int(((pop) & (y == 1)).sum())
    missed = int(((~pop) & (y == 0)).sum())
    no_pop_buy = int(((~pop) & (y == 1)).sum())
    value = SAVE * tp_leaver - DISC * fp_buyer
    recall = tp_leaver / max(tp_leaver + missed, 1)
    precision = tp_leaver / max(tp_leaver + fp_buyer, 1)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        card("Visitors shown the popup", f"{pop.mean():.1%}", f"budget {BUDGET:.0%}")
    with m2:
        card("Precision", f"{precision:.1%}", "popups that reached a leaver")
    with m3:
        card("Recall", f"{recall:.1%}", "leavers who got a popup")
    with m4:
        card("Value of popups", f"${value:,}", f"{fp_buyer:,} wasted discounts (${DISC * fp_buyer:,})")
    if pop.mean() > BUDGET:
        st.warning(f"At this cutoff {pop.mean():.0%} of visitors get the popup, over the {BUDGET:.0%} budget.")

    grid = np.round(np.arange(0.01, 0.401, 0.005), 3)
    curve = pd.DataFrame({
        "cutoff": grid,
        "share": [(probs < g).mean() for g in grid],
        "value": [SAVE * ((probs < g) & (y == 0)).sum() - DISC * ((probs < g) & (y == 1)).sum() for g in grid],
    })
    base = alt.Chart(curve).encode(
        x=alt.X("share:Q", title="Share of visitors shown the popup", axis=alt.Axis(format="%"),
                scale=alt.Scale(domain=[0, 1])),
        y=alt.Y("value:Q", title="Value of popups ($)", axis=alt.Axis(format="$,.0f")),
    )
    line = base.mark_line(color=TEAL, strokeWidth=3).encode(
        tooltip=[alt.Tooltip("cutoff:Q", format=".3f", title="Cutoff"), alt.Tooltip("share:Q", format=".1%", title="Shown"),
                 alt.Tooltip("value:Q", format="$,.0f", title="Value")])
    cap = alt.Chart(pd.DataFrame({"x": [BUDGET]})).mark_rule(color=INK, strokeDash=[5, 4]).encode(x="x:Q")
    cap_label = alt.Chart(pd.DataFrame({"x": [BUDGET], "y": [curve["value"].max()], "t": [f"{BUDGET:.0%} popup cap"]})).mark_text(
        align="left", dx=6, dy=4, color=INK).encode(x="x:Q", y="y:Q", text="t:N")
    here = alt.Chart(pd.DataFrame({"share": [pop.mean()], "value": [value]})).mark_point(
        size=140, filled=True, color=TEAL, stroke="white", strokeWidth=2).encode(x="share:Q", y="value:Q")
    st.altair_chart((line + cap + cap_label + here).properties(height=300), width="stretch")
    st.caption("Without the cap, value keeps rising as more people get the popup, so a popup for everyone would win. "
               "The cap is what makes the ranking worth having. The dot is the cutoff on the slider.")

    cm = pd.DataFrame([[no_pop_buy, fp_buyer], [missed, tp_leaver]],
                      index=["Actually bought", "Actually left"], columns=["No popup", "Popup shown"])
    st.markdown(f"**Confusion matrix at a cutoff of {t:.3f}** (test months, {len(y):,} visits; positive = left, "
                f"so the layout is [[TN, FP], [FN, TP]])")
    st.dataframe(cm, width="content")
    st.caption(f"Chosen cutoff: {THRESHOLD:.3f}, set so that {BUDGET:.0%} of training visitors fall below it. "
               f"Raising the cutoff reaches more leavers but wastes more discounts and uses more of the popup budget.")

# ---------------- Limits ----------------
with tab_limits:
    st.subheader("When not to trust it")
    seg = pd.DataFrame(meta["segments"])
    weakest = seg.loc[seg["AUC"].idxmin()]
    other = seg.loc[seg.VisitorType == "Other"].iloc[0]

    l1, l2, l3 = st.columns(3)
    with l1:
        card("Weakest segment", VISITOR_LABELS.get(weakest["VisitorType"], weakest["VisitorType"]) + "s",
             f"AUC {weakest['AUC']:.3f} on {int(weakest['test_rows']):,} test visits (0.5 = coin flip)")
    with l2:
        card("Barely seen", "'Other' visitors", f"{int(other['train_rows'])} in training, {int(other['test_rows'])} in test")
    with l3:
        card("Season shift", f"{meta['popup_share_test']:.0%} shown", f"not {BUDGET:.0%}: holiday visitors buy more")

    st.write("")
    st.markdown(
        f"- **Mid-visit vs. end-of-visit:** the popup fires mid-visit, but the data records end-of-visit totals "
        f"(pages, time, bounce and exit rates). Real mid-visit accuracy will likely be lower than shown here.\n"
        f"- **Season shift:** the cutoff was set on Feb–Oct. Re-set it each season.\n"
        f"- **Training range:** inputs are limited to what the model saw (e.g. up to "
        f"{rg['ProductRelated'][1]:.0f} product pages and {rg['ProductRelated_Duration'][1] / 60:.0f} minutes on product pages).\n"
        f"- **Assumed dollars:** $100 average order, 10% discount, popup saves 1 in 5 leavers. These are assumptions, not measurements."
    )
    st.markdown("**Do not use it** to decide who gets a *bigger* discount or to judge individual customers. It only ranks visits for one popup.")
    seg_show = seg.assign(VisitorType=seg["VisitorType"].map(VISITOR_LABELS)).rename(columns={
        "VisitorType": "Visitor type", "test_rows": "Test visits", "train_rows": "Training visits",
        "buy_rate": "Buy rate (test)", "AUC": "AUC"})
    st.dataframe(seg_show, hide_index=True, width="content")
