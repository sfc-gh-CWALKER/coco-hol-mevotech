import re
from pathlib import Path

import streamlit as st

from components import render_hero, render_clue

STATIC = Path(__file__).parent.parent / "static"


def shot(name, caption):
    p = STATIC / name
    if p.exists():
        st.image(str(p), caption=caption)


def md(t):
    return re.sub(r"</?code>", "`", t.replace("<b>", "**").replace("</b>", "**").replace("<i>", "*").replace("</i>", "*"))


def step(num, title, what, how, why, found, img=None, caption=""):
    what, how, why, found = md(what), md(how), md(why), md(found or "")
    st.markdown("---")
    st.markdown(f"### Step {num} · {title}")
    with st.container(border=True):
        st.markdown(f"""**:material/flag: What it does**  
{what}

**:material/build: How it does it**  
{how}

**:material/lightbulb: Why it matters**  
{why}""")
    if found:
        st.success(f"**What we found:** {found}")
    if img:
        shot(img, caption)


render_hero(
    "Lab 3 · Walkthrough",
    "Predict Next Quarter's Sales: the finished lab, step by step",
    "A guided tour of the finished Lab 3. Each step says <b>what it does</b>, <b>how</b>, <b>why it matters</b> and <b>what we found</b>, in plain language. No ML background needed.",
    ["📓 One notebook", "📈 Forecast in SQL", "🆚 Tested against the planners", "🤝 ML + planners", "📊 Into the agent and dashboard"],
)

st.info("""**The question for the afternoon.** This morning we found *why* fill rate is below 94%. Finance's next question is *how much will we sell next quarter?* Today the planners answer that in Excel, and nobody has ever scored how accurate it is.

**The idea in one line:** build a forecast, **test it fairly against the planners' own numbers**, then combine the two, and hand the result to the same agent and dashboard from this morning.

Want to do it yourself? Every prompt is on the **Lab 3** page.""")

with st.container(border=True):
    st.markdown("""**:material/school: Five words you'll hear**

- **Forecast model:** software that learns the pattern in past sales (trend, seasons) and projects it forward.
- **Holdout (or backtest):** hide the last three months from the model, ask it to predict them, then compare with what really happened. It's an exam where we already know the answers.
- **Error (MAPE):** how far off the forecast was, on average, as a percentage. **Lower is better.** 5% means "off by about 5 in every 100 dollars".
- **Feature:** an extra input the model can learn from. Here, the planners' forecast.
- **Range (prediction interval):** a likely low and high, not just one number. A wide range means "less certain".""")

step(0, "Create the notebook",
     "Opens a Snowflake notebook called FILL_RATE_ANALYTICS, connected to this morning's MEVO_HOL data.",
     "In Snowsight Workspaces, CoCo creates the notebook and the first cells. It runs as your role, on a small warehouse.",
     "Everything happens in one shared, governed place, not in a spreadsheet on someone's laptop. Anyone on the team can rerun it next month.",
     None)

step(1, "Fill-rate trend",
     "Draws fill rate for the last 24 months against the 94% target.",
     "A <b>SQL cell</b> reads the Gold fact table, and its result flows straight into a <b>Python cell</b> that draws the chart. No export in between.",
     "This is the BI team's ask: SQL and Python side by side. It also confirms we're working from the same numbers as this morning.",
     "Fill rate has been at about 92% since August, below target every month.",
     "lab2_fill_rate_chart.png", "24 months of fill rate, with the 94% target and the months below it marked.")

step(2, "Root cause: reason, product line, supplier",
     "Breaks short shipments down by why they happened, which product line, and which supplier.",
     "Grouped SQL with two charts: short units by reason and line, then suppliers ranked by how many shorts they cause.",
     "It turns \"we're short\" into \"here is who and what to fix\": a Supply Chain use case, by business area.",
     "One supplier, <b>Pune Precision Bearings</b>, drives almost half of the short units since August, mostly on <b>Wheel Hub Assemblies</b>.",
     "lab2_supplier_pareto.png", "Short-shipped units by supplier since August: Pune Precision Bearings is about half.")

step(3, "Build monthly sales and run a fair test",
     "Totals sales by product line per month, then trains a first forecast with the last three months (Sep to Nov 2026) hidden.",
     "One SQL statement, <code>SNOWFLAKE.ML.FORECAST</code>, trains a model per product line. No Python libraries, no servers to set up.",
     "Hiding three months lets us score the model honestly before anyone trusts it. We also learned to forecast <b>monthly</b>, the way Finance plans: weekly totals were mostly noise from a few big orders.",
     "Moving from weekly to monthly cut the error on Control Arms from about 49% to about 6%, at no extra cost.",
     "lab2_backtest.png", "Forecast (line) vs what really happened (dots) on the hidden months. The grey band is the likely range.")

step(4, "ML vs the planners' Excel",
     "Scores the ML forecast and the planners' forecast on the same three hidden months.",
     "Compares each forecast with actual sales and computes the average error per product line.",
     "This is the honest check. Instead of \"ML is better\", we measure it, line by line.",
     "ML alone won on just one line, <b>Control Arms</b> (about 6% vs 11%). On the others the planners did better: they know things history can't show, like supplier problems and customer commitments.",
     "lab2_ml_vs_planner.png", "Average error per product line on the hidden quarter: ML (blue) vs the planners (orange). Shorter is better.")

step(5, "Combine them: ML + planners",
     "Retrains the model with the planners' forecast as an extra input.",
     "Adds a PLANNER_VALUE column to the training data. The model learns <b>when</b> to lean on the planners and when to trust the history. <code>EXPLAIN_FEATURE_IMPORTANCE</code> shows how much it used them.",
     "It isn't ML <i>or</i> people. The planners' judgement becomes an input, and the result is measurable.",
     "On TTX Brake Pads the error drops from about 11% (planners alone) to about <b>2%</b>. Stabilizer Links goes from about 12% to 7%. The planners' number is the model's most important input.",
     "lab2_feature_importance.png", "How much the model leaned on the planners' forecast, per product line.")

step(6, "Forecast Q1 2027 and save it",
     "Predicts January to March 2027 for every product line, with a low and high range, and saves it to a Gold table.",
     "Retrains on all history up to November, forecasts three months ahead, and writes <code>MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR</code>.",
     "A forecast in a governed table can be used by everyone: Finance, Supply Chain, the agent and the dashboard.",
     "Q1 2027 is about <b>$10.7M</b>, against $11.9M in Q1 2026. <b>Wheel Hub</b> is forecast about 30% down and has the widest range ($2.2M to $3.5M): the line we need to fix is also the one we're least sure about.",
     "lab2_q1_forecast.png", "Q1 2027 forecast with its range (orange) next to Q1 2026 actuals (blue).")

step(7, "Ask the agent about the forecast",
     "Adds the forecast and stock-risk tables to this morning's semantic view, then asks the agent about Q1.",
     "CoCo updates the semantic view and re-grants access to the Finance and Supply Chain roles. Then we test the agent in the Snowsight preview.",
     "The same assistant now answers <i>what happened</i>, <i>why</i>, and <i>what's next</i>. One place to ask, and no new tool to learn.",
     "The agent answers Q1 questions by product line. Check the table it shows, not just its first sentence: the numbers come straight from the semantic view.",
     None)

step(8, "Add a Forecast tab to the dashboard",
     "Adds a Forecast tab to the Monday fill-rate dashboard from Lab 2.",
     "CoCo adds tiles: the Q1 total, a chart by product line with the range, and a table. Then publish the changes.",
     "Leadership sees the plan next to the fill-rate tiles, with the same roles and masking, at the same CoWork link.",
     "One dashboard now shows where we are and where we're heading.",
     "lab2_forecast_tab.png", "The Forecast tab: Q1 2027 total and the forecast by product line, with range lines.")

st.markdown("---")
render_clue("<b>The one-line story:</b> we didn't replace the planners, we made them measurable. Mevotech has a tested Q1 2027 forecast of about $10.7M with a range on every line, built in SQL by the BI team in an afternoon, and the line we need to fix, Wheel Hub, is also the one we're least sure about.", "~$10.7M", "Q1 2027", "🎯")

with st.container(border=True):
    st.markdown("""**:material/arrow_forward: Where this goes next**

- **Retrain every month** with a scheduled task, as each month's planner file arrives.
- **Choose the best approach per line:** ML on steady lines, ML + planners where it wins, planners elsewhere.
- **Predict, not just forecast:** questions like *which SKUs will stock out?* or *which orders will ship short?* are a good fit for **ML Studio**, the no-code option on the next page.""")
st.caption("Numbers from the lab data (holdout September to November 2026; forecast January to March 2027).")
