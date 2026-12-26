import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Are top hotels better?", page_icon="🏨", layout="wide")

# ---------- Pick colors that are readable in light or dark mode ----------
if st.context.theme.type == "dark":
    TEAL, GRAY, TEXT, SOFT = "#35B3CC", "#A9B7C0", "#F2F5F7", "#B4C1C9"
    CARD, BORDER = "#1D2830", "#34434D"
else:
    TEAL, GRAY, TEXT, SOFT = "#0F6E84", "#93A4AF", "#16252E", "#52636E"
    CARD, BORDER = "#FFFFFF", "#DCE4E9"

COLORS = {"Random order": TEAL, "Expedia order": GRAY}

# ---------- Page styling ----------
st.markdown(f"""
<style>
.block-container {{max-width: 1120px; padding-top: 3.5rem; padding-bottom: 4rem;}}
h1 {{font-size: 2.7rem !important; letter-spacing: -0.02em; padding-bottom: 0.2rem;}}
h2 {{font-size: 1.55rem !important; padding-top: 2.2rem !important;}}
.lead {{font-size: 1.2rem; line-height: 1.55; color: {TEXT}; max-width: 46rem;}}
.card {{background: {CARD}; border: 1px solid {BORDER}; color: {TEXT}; border-radius: 12px;
       padding: 1.4rem 1.6rem; margin-bottom: 0.8rem;}}
.card.main {{background: #0F6E84; border-color: #0F6E84; color: #fff;}}
.card .label {{font-size: 1rem; font-weight: 600;}}
.card .big {{font-size: 3.6rem; font-weight: 700; line-height: 1.15;}}
.card .unit {{font-size: 1.4rem; font-weight: 600;}}
.card .note {{font-size: 1rem; line-height: 1.45; color: {SOFT};}}
.card.main .note {{color: #DDEFF3;}}
</style>
""", unsafe_allow_html=True)

# ---------- Load the summary files ----------
@st.cache_data
def load(name):
    return pd.read_csv(f"data/{name}.csv")

positions, top_n, traits = load("positions"), load("top_n"), load("traits")

# ---------- Title and main answer ----------
base5 = top_n[(top_n["top_n"] == 5) & (top_n["outcome"] == "clicked")].set_index("order")
st.title("Are top hotels better, or just on top?")
st.markdown(
    f"<p class='lead'>Both, but position alone does a lot. When Expedia showed hotels in "
    f"<b>random order</b>, the top 5 were still <b>{base5.loc['Random order', 'times']:.1f} "
    f"times as likely</b> to be clicked as hotels lower on the page.</p>",
    unsafe_allow_html=True)

# ---------- Controls ----------
left, right = st.columns(2)
outcome = left.segmented_control("What to measure", ["clicked", "booked"], default="clicked",
                                 format_func={"clicked": "Clicks", "booked": "Bookings"}.get)
n = right.segmented_control("What counts as a top hotel", [1, 3, 5, 10], default=5,
                            format_func=lambda x: f"Top {x}")
outcome, n = outcome or "clicked", n or 5   # keep a choice if someone unclicks

# ---------- Headline cards ----------
view = top_n[(top_n["top_n"] == n) & (top_n["outcome"] == outcome)].set_index("order")

def card(order, label, style=""):
    r = view.loc[order]
    top_label = "The #1 hotel" if n == 1 else f"Top {n} hotels"
    return (f"<div class='card {style}'><div class='label'>{label}</div>"
            f"<div class='big'>{r['times']:.1f}x <span class='unit'>as likely</span></div>"
            f"<div class='note'>{top_label}: {r['top_rate']:.1f}% {outcome}<br>"
            f"Hotels below: {r['lower_rate']:.1f}% {outcome}</div></div>")

a, b = st.columns(2)
a.markdown(card("Random order", "Random order: mostly the effect of position", "main"),
           unsafe_allow_html=True)
b.markdown(card("Expedia order", "Expedia's order: position plus better hotels"),
           unsafe_allow_html=True)

# ---------- Chart: rate by position ----------
def position_chart(data, height=320):
    # only list the lines that are actually on this chart
    shown = [o for o in COLORS if o in set(data["order"])]
    color_scale = alt.Scale(domain=shown, range=[COLORS[o] for o in shown])
    # shaded band marks the hotels counted as "top"
    band = alt.Chart(pd.DataFrame({"start": [0.5], "end": [n + 0.5]})).mark_rect(
        color=TEAL, opacity=0.13).encode(x="start:Q", x2="end:Q")
    base = alt.Chart(data).encode(
        x=alt.X("position:Q", title="Position on the page (1 = top)",
                scale=alt.Scale(domain=[0.5, 30.5], nice=False),
                axis=alt.Axis(values=[1, 5, 10, 15, 20, 25, 30], format="d", grid=False)),
        y=alt.Y(f"{outcome}:Q", title=None,
                axis=alt.Axis(labelExpr="datum.label + '%'", tickCount=4)),
        color=alt.Color("order:N", scale=color_scale, title=None,
                        legend=alt.Legend(orient="top", labelFontSize=14)),
        tooltip=[alt.Tooltip("order", title="Order"), alt.Tooltip("position", title="Position"),
                 alt.Tooltip(f"{outcome}:Q", title=f"% {outcome}", format=".1f")])
    lines = base.mark_line(strokeWidth=3) + base.mark_circle(size=45, opacity=1)
    return (band + lines).properties(height=height).configure_view(strokeWidth=0).configure_axis(
        labelFontSize=13, titleFontSize=13, labelColor=SOFT, titleColor=SOFT)

if outcome == "clicked":
    st.header("Clicks fall as hotels move down the page")
    st.altair_chart(position_chart(positions))
else:
    st.header("Bookings fall as hotels move down the page")
    for col, order in zip(st.columns(2), ["Random order", "Expedia order"]):
        col.altair_chart(position_chart(positions[positions["order"] == order], 260))
    st.caption("The two charts use different scales. Don't compare booking rates between them: "
               "searches with bookings are overrepresented, mainly in Expedia's order.")
st.caption("The shaded area shows the hotels counted as top hotels. The dips at positions "
           "5, 11, 17, and 23 are unexplained, but leaving them out doesn't change the result.")

# ---------- What people book ----------
st.header("People book higher-rated, cheaper, and better-located hotels")
traits["more"] = (traits["times"] - 1) * 100
traits["label"] = traits["more"].map("{:.0f}% more likely to be booked".format)
bars = alt.Chart(traits).encode(
    x=alt.X("more:Q", axis=None, scale=alt.Scale(domain=[0, traits["more"].max() * 1.75])),
    y=alt.Y("trait:N", sort="-x", title=None,
            axis=alt.Axis(labelLimit=260, labelFontSize=15, labelColor=TEXT,
                          ticks=False, domain=False, labelPadding=12)))
st.altair_chart((bars.mark_bar(color=TEAL, height=30, cornerRadiusEnd=4)
                 + bars.mark_text(align="left", dx=10, fontSize=15, color=TEXT).encode(text="label"))
                .properties(height=165).configure_view(strokeWidth=0))
st.caption("From random-order searches, compared with other hotels in the same search. "
           "This shows what people prefer, not what causes a booking.")

# ---------- A/B test planner ----------
st.header("How big would a test of a new ranking need to be?")
c1, c2 = st.columns([1.1, 1], gap="large")
with c1:
    base = st.slider("Searches that end in a booking today", 1.0, 20.0, 5.0, 0.5, format="%.1f%%") / 100
    lift = st.slider("Smallest improvement worth detecting", 1, 20, 5, format="%d%%") / 100
new = base * (1 + lift)
spread = base * (1 - base) + new * (1 - new)
# 2.8 = 80% chance of detecting the change at p < 0.05
size = 2.8 ** 2 * spread / (new - base) ** 2
c2.markdown(f"<div class='card'><div class='label'>Searches needed per version</div>"
            f"<div class='big'>{round(size, -3) if size >= 1000 else size:,.0f}</div>"
            f"<div class='note'>To detect a rise from {base:.2%} to {new:.2%}. Today's rate is "
            f"an assumption, because this data can't show the real one.</div></div>",
            unsafe_allow_html=True)

# ---------- Recommendation and limits ----------
st.header("What I'd do next")
st.write("Don't judge hotels by raw clicks. Correct clicks for position, then A/B test a "
         "ranking that gives more weight to stars, price, and location.")

with st.expander("Data and limitations"):
    st.markdown("""
- **Data:** [Expedia hotel searches, Kaggle 2013](https://www.kaggle.com/c/expedia-personalized-sort).
  About 9.9 million hotel listings. This is a personal project and isn't affiliated with Expedia.
- **Balance:** in random order, top-5 hotels still had 4.3% more stars. The result held
  for hotels with the same star rating, but other traits could differ.
- **Bookings:** rates here aren't real-world rates.
- **Age:** the data is from 2013, and shoppers may behave differently now.
""")
st.caption("Built by Dhilan Vivek with Python, pandas, and Streamlit")
