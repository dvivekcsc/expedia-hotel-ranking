import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Hotel ranking analysis", layout="wide")

# ---------- Load the summary files ----------
@st.cache_data
def load(name):
    return pd.read_csv(f"data/{name}.csv")

positions, top_n, traits = load("positions"), load("top_n"), load("traits")

COLORS = alt.Scale(domain=["Random order", "Expedia order"],
                   range=["#1f77b4", "#9aa7b2"])

# ---------- Title ----------
st.title("Are top hotels better, or just on top?")
st.write("Hotels at the top of a results page get more clicks. This dashboard uses "
         "searches shown in random order to separate position from hotel quality.")

# ---------- Controls ----------
left, right = st.columns(2)
outcome = left.radio("Measure", ["clicked", "booked"], format_func=str.capitalize,
                     horizontal=True)
n = right.select_slider("Count as a top hotel", options=[1, 3, 5, 10], value=5,
                        format_func=lambda x: f"Top {x}")

# ---------- Headline numbers ----------
view = top_n[(top_n["top_n"] == n) & (top_n["outcome"] == outcome)].set_index("order")
rand, exp = view.loc["Random order"], view.loc["Expedia order"]

a, b = st.columns(2)
a.metric("Random order: mostly position", f"{rand['times']:.1f}x as likely")
a.caption(f"Top {n}: {rand['top_rate']:.1f}% {outcome}. Lower: {rand['lower_rate']:.1f}%.")
b.metric("Expedia order: position plus better hotels", f"{exp['times']:.1f}x as likely")
b.caption(f"Top {n}: {exp['top_rate']:.1f}% {outcome}. Lower: {exp['lower_rate']:.1f}%.")
if outcome == "booked":
    st.info("Don't compare booking rates between the two orders. Searches with bookings "
            "are overrepresented, mainly in Expedia order.")

# ---------- Chart: rate by position ----------
st.subheader(f"Share of hotels {outcome}, by position")
line = alt.Chart(positions).mark_line(point=True).encode(
    x=alt.X("position:Q", title="Position on page (1 = top)"),
    y=alt.Y(f"{outcome}:Q", title=f"% {outcome}"),
    color=alt.Color("order:N", scale=COLORS, title=None, legend=alt.Legend(orient="top")),
    tooltip=["order", "position", alt.Tooltip(f"{outcome}:Q", format=".1f")])
st.altair_chart(line)

# ---------- What people book, and the test planner ----------
c1, c2 = st.columns(2)
with c1:
    st.subheader("What people book in random order")
    bars = alt.Chart(traits).mark_bar(color="#1f77b4").encode(
        x=alt.X("times:Q", title="Times as likely to be booked (1 = no difference)"),
        y=alt.Y("trait:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
        tooltip=["trait", alt.Tooltip("times:Q", format=".2f")])
    st.altair_chart(bars)
    st.caption("This shows what people prefer, not what causes a booking.")

with c2:
    st.subheader("Plan the A/B test")
    base = st.slider("Searches that end in a booking today (%)", 1.0, 20.0, 5.0, 0.5) / 100
    lift = st.slider("Improvement to detect (%)", 1, 20, 5) / 100
    new = base * (1 + lift)
    spread = base * (1 - base) + new * (1 - new)
    # 2.8 = 80% chance of detecting the change at p < 0.05
    size = 2.8 ** 2 * spread / (new - base) ** 2
    st.metric("Searches needed per version", f"{round(size, -3):,.0f}")
    st.caption(f"Detects a rise from {base:.2%} to {new:.2%}. The starting rate is an "
               "assumption, because this data can't show the real one.")

# ---------- Recommendation and limits ----------
st.subheader("Recommendation")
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
