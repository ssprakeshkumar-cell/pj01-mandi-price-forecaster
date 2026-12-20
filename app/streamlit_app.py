"""PJ01 Mandi Price Forecaster: web app.

Run locally:   streamlit run app/streamlit_app.py
It reads the files the pipeline wrote to outputs/. Run the pipeline first.
Colours and sizes come from docs/02_design/02_design_tokens_v1.json (theme: .streamlit/config.toml).
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mandi_forecaster import analytics  # noqa: E402
from mandi_forecaster.config import OUTPUT_DIR, load_settings  # noqa: E402
from mandi_forecaster.fair_price import fair_price_this_week  # noqa: E402
from mandi_forecaster.whatsapp import VENDOR_NOTE  # noqa: E402

st.set_page_config(page_title="Amritsar Vegetable Price Forecast", page_icon="🧅", layout="centered")
settings = load_settings()
TOKENS = json.loads((ROOT / "docs" / "02_design" / "02_design_tokens_v1.json").read_text(encoding="utf-8"))
COLOR = TOKENS["color"]

# Phone-friendly details the theme file cannot set: big tap targets, darker captions, compact number cards.
TAP = TOKENS["layout"]["tap_target_min_px"]
st.html(f"""<style>
[data-testid="stRadio"] [role="radiogroup"] label {{ min-height: {TAP}px; display: flex; align-items: center; }}
[data-testid="stExpander"] summary, [data-testid="stSelectbox"] [role="group"] {{ min-height: {TAP}px; }}
[data-testid="stCaptionContainer"] {{ color: {COLOR["ink_muted"]}; opacity: 1; }}
.st-key-headline {{ align-items: stretch; flex-wrap: nowrap; }}
.st-key-headline > div {{ flex: 1 1 0; min-width: 0; }}
[data-testid="stMetric"] {{ background: {COLOR["surface_alt"]}; padding: {TOKENS["space"]["s"]}px; height: 100%; }}
[data-testid="stMetric"] > div {{ padding: 0; }}
[data-testid="stMetricLabel"] * {{ white-space: normal; }}
[data-testid="stMainBlockContainer"] {{ padding-top: 4rem; padding-bottom: 2rem; }}
</style>""")


@st.cache_data(ttl=3600)
def load_outputs():
    files = {name: OUTPUT_DIR / f"{name}.csv" for name in ("forecasts", "history", "backtest_metrics")}
    if not all(p.exists() for p in files.values()):
        return None
    data = {k: pd.read_csv(p) for k, p in files.items()}
    data["meta"] = json.loads((OUTPUT_DIR / "run_meta.json").read_text(encoding="utf-8"))
    for key in ("forecasts", "history"):
        date_col = "target_date" if key == "forecasts" else "date"
        data[key][date_col] = pd.to_datetime(data[key][date_col])
    return data


def session_id() -> str:
    if "sid" not in st.session_state:
        st.session_state.sid = uuid.uuid4().hex[:12]
        analytics.track("app_opened", st.session_state.sid)
    return st.session_state.sid


data = load_outputs()
st.title("Amritsar vegetable prices: what next?")
st.caption("Onion, potato and tomato forecasts from Agmarknet mandi data. Updated weekly.")

if data is None:
    st.error("No forecasts yet. Run `python -m mandi_forecaster.pipeline` first.")
    st.stop()

sid = session_id()
meta = data["meta"]
if meta.get("data_mode") == "SYNTHETIC":
    st.warning(
        "DEMO MODE: these numbers come from SYNTHETIC sample data, not real mandi prices. "
        "Do not use them for buying decisions."
    )

col1, col2 = st.columns(2)
commodity = col1.selectbox("Vegetable", settings.commodities)
audience = col2.radio("I am a…", ["Household / student", "Restaurant / trader"], horizontal=True)
household = audience.startswith("Household")
view_label = st.radio("Forecast", ["Next 7 days", "Next 4 weeks"], horizontal=True)
view = "daily" if view_label == "Next 7 days" else "weekly"

if st.session_state.get("last_choice") != (commodity, audience, view):
    analytics.track("forecast_viewed", sid, {"commodity": commodity, "audience": audience, "view": view})
    st.session_state.last_choice = (commodity, audience, view)

fc = data["forecasts"].query("commodity == @commodity and view == @view").sort_values("horizon")
hist = data["history"].query("commodity == @commodity and view == @view")
if fc.empty:
    st.info(f"No {view} forecast for {commodity} yet. Check outputs/run_meta.json for the reason.")
    st.stop()

# Prices in Rs per kg for both audiences: households see shop prices, businesses see mandi prices.
if household:
    point, low, high = "retail_rs_kg", "retail_low_rs_kg", "retail_high_rs_kg"
    hist_price = hist["retail_rs_kg"]
    price_name = "Shop price (Rs/kg)"
else:
    fc = fc.assign(
        mandi_kg=fc["mandi_rs_qtl"] / 100, mandi_low_kg=fc["mandi_low_rs_qtl"] / 100, mandi_high_kg=fc["mandi_high_rs_qtl"] / 100
    )
    point, low, high = "mandi_kg", "mandi_low_kg", "mandi_high_kg"
    hist_price = hist["price"] / 100
    price_name = "Mandi price (Rs/kg)"

latest = float(hist_price.iloc[-1])
nxt = fc.iloc[0]
last = fc.iloc[-1]
change = last[point] / latest - 1

# A horizontal container keeps the three numbers side by side on a phone; st.columns would stack them.
next_label = "Next day" if view == "daily" else f"Week to {nxt['target_date']:%d %b}"
last_label = f"In {len(fc)} {'days' if view == 'daily' else 'weeks'}"
st.markdown(f"**{price_name}**")
with st.container(key="headline", horizontal=True, gap="xsmall"):
    st.metric("Latest", f"Rs {latest:.1f}", border=True)
    st.metric(next_label, f"Rs {nxt[point]:.1f}", border=True)
    # "inverse": a rise is red and a fall is green, because the reader is a buyer.
    st.metric(last_label, f"Rs {last[point]:.1f}", f"{change:+.0%}", delta_color="inverse", border=True)
st.caption(
    f"Latest: {pd.to_datetime(hist['date'].iloc[-1]):%d %b}. Likely range: {next_label[0].lower() + next_label[1:]} "
    f"Rs {nxt[low]:.1f}–{nxt[high]:.1f}, {last_label.lower()} Rs {last[low]:.1f}–{last[high]:.1f}."
)

if not household:
    fair = fair_price_this_week(data["forecasts"], commodity, pd.Timestamp.now("Asia/Kolkata").tz_localize(None))
    with st.container(border=True, gap="xsmall"):
        if fair:
            st.markdown(f"**Fair price this week: Rs {fair['low']:.1f}–{fair['high']:.1f}/kg**")
            st.caption(f"Likely mandi price for {commodity.lower()}, week to {fair['week_to']:%d %b}. It is not a delivered price.")
        else:
            st.caption("No fair price for this week: the saved forecasts are out of date.")
        st.markdown(VENDOR_NOTE)

if change > 0.05:
    st.info(f"{commodity} prices are likely to **rise**. If you can store it, buying sooner may cost less.")
elif change < -0.05:
    st.info(f"{commodity} prices are likely to **fall**. If you can wait, buying later may cost less.")
else:
    st.info(f"{commodity} prices are likely to stay **about the same**.")

if household:
    if fc["retail_basis"].iloc[0] == "estimated":
        st.caption("Shop prices = mandi price × a typical shop markup. This is an estimate, not a measured shop price.")
    else:
        st.caption("Shop prices = mandi price × the shop markup measured from government retail data over the last 8 weeks.")

# Chart: recent history plus the forecast with its likely range.
window = 90 if view == "daily" else 52
recent = pd.DataFrame({"date": pd.to_datetime(hist["date"]), "price": hist_price.to_numpy()}).tail(window)
future = pd.DataFrame({"date": fc["target_date"], "price": fc[point], "low": fc[low], "high": fc[high]})
if view == "daily":
    future = future[fc["mandi_usually_open"].to_numpy()]
base = alt.Chart(recent).mark_line(color=COLOR["actual_price_line"]).encode(
    x=alt.X("date:T", title=None), y=alt.Y("price:Q", title=price_name, scale=alt.Scale(zero=False))
)
band = alt.Chart(future).mark_area(opacity=COLOR["forecast_band_opacity"], color=COLOR["forecast_line"]).encode(x="date:T", y="low:Q", y2="high:Q")
line = alt.Chart(future).mark_line(color=COLOR["forecast_line"], point={"color": COLOR["forecast_line"]}).encode(
    x="date:T", y="price:Q", tooltip=[alt.Tooltip("date:T", format="%d %b"), alt.Tooltip("price:Q", format=".1f")]
)
st.altair_chart(base + band + line, width="stretch")
st.caption("Blue: actual prices. Orange: forecast. Shaded: where the price is likely to fall 8 times out of 10.")

table = pd.DataFrame({
    "Date": fc["target_date"].dt.strftime("%a %d %b"),
    "Rs/kg": fc[point].map("{:.1f}".format),
    "Likely range": fc[low].map("{:.1f}".format) + "–" + fc[high].map("{:.1f}".format),
})
if view == "daily":
    table["Mandi"] = fc["mandi_usually_open"].map({True: "open", False: "closed"})
st.dataframe(table, hide_index=True, width="stretch")

with st.expander("How accurate is this?"):
    metrics = data["backtest_metrics"].query("commodity == @commodity and view == @view")
    chosen = fc["model"].iloc[0]
    summary = metrics.groupby("model")[["mape_pct", "direction_hit_pct"]].mean()
    summary = summary.map("{:.1f}".format).rename_axis("Method")
    summary.columns = ["Error %", "Direction %"]  # short names so the table fits a phone
    st.write(
        f"We tested every method on the last {settings.view(view)['backtest_len']} "
        f"{'days' if view == 'daily' else 'weeks'} of data, as if we had forecast in the past. "
        f"The method used now is **{chosen}**."
    )
    st.dataframe(summary, width="stretch")
    st.caption(
        "'Error %' is how far forecasts were from the actual price, on average. "
        "'Direction %' is how often we correctly said up or down when the price moved more than 1%."
    )

with st.expander("About this tool"):
    st.write(
        "Prices come from Agmarknet (Government of India) wholesale mandi reports for Amritsar. "
        "Shop prices use Department of Consumer Affairs retail data where available. "
        "Forecasts are estimates and can be wrong, especially after sudden weather or policy changes. "
        "This tool does not give financial advice."
    )
    st.write("No personal data is collected. We count anonymous visits to improve the tool.")
    form = settings.project.get("feedback_form_url")
    if form:
        st.link_button("Give feedback (2 minutes)", form)

st.caption(f"Last updated {meta['run_at'][:10]} · PJ01 Mandi Price Forecaster")
