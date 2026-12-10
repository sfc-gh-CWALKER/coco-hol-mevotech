import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_presenter

render_session_header(5, "Notebooks: Python, SQL & ML", "1:00 PM", "60 min", "FILL_RATE_ANALYTICS notebook: Supply Chain root cause and at-risk SKUs, Finance customer risk and a next-quarter sales forecast")

st.info(""":material/school: **With Michelle Li, Snowflake data scientist.** Michelle opens with how ML works end to end in Snowflake, including a look at **ML Studio** (private preview: guided, no-code AutoML), then you build the notebook below. Use cases by business area: **Supply Chain** gets root cause and at-risk SKUs; **Finance** gets customer risk, penalty exposure and the sales forecast.""")

render_technologies_used([
    {"name": "Snowflake Notebooks (Workspaces)", "description": "Python and SQL cells side by side, running inside Snowflake. No laptop setup, no data extracts, and the same RBAC as the rest of the account.", "icon": "science"},
    {"name": "Snowpark for Python", "description": "A DataFrame API that pushes work down into Snowflake. Pull only the small result into pandas when you need it.", "icon": "code"},
    {"name": "Snowflake ML FORECAST", "description": "A built-in time-series model (SNOWFLAKE.ML.FORECAST). One SQL call trains and predicts many series at once, with prediction intervals.", "icon": "trending_up"},
])

render_split(
    you=["Create a notebook in Workspaces", "Paste 4 prompts into CoCo inside the notebook", "Read the code and charts"],
    coco=["Writes and runs SQL and Python cells", "Finds the root cause and at-risk SKUs", "Trains a forecast model and plots next quarter"],
)

st.markdown("---")
render_step(1, "Create the notebook", 3)
with st.container(border=True):
    st.markdown("""
In Snowsight, go to **Projects, then Workspaces**, and choose **+ Add new, then Notebook**. Name it `FILL_RATE_ANALYTICS` and select warehouse `MEVO_WH`.
Open the **Cortex Code** panel inside the workspace and paste each prompt below. CoCo writes and runs the cells for you.

:material/lightbulb: Read the code CoCo writes. The goal is for the team to leave knowing *how* Python and SQL work together here, not just that they do.
""")

render_step(2, "Fill-rate trend", 10)

PROMPT_5_1 = """In this notebook, using data in MEVO_HOL.GOLD:

1. Add a Python cell that gets the active Snowpark session and sets the context to MEVO_HOL.GOLD and warehouse MEVO_WH.
2. Add a SQL cell that computes the network fill rate by month from FACT_ORDER_LINE_FILL (SUM(SHIPPED_QTY)/SUM(ORDERED_QTY)), plus ordered units and shipped revenue.
3. Add a Python cell that turns that result into a pandas DataFrame and plots monthly fill rate as a line with a horizontal 94% target line. Highlight the months below target.
4. Add a markdown cell summarizing the trend in 3 bullets.

Run all cells."""

render_prompt("Prompt 5.1", "Set Up & Fill-Rate Trend", PROMPT_5_1)
render_expected("A line chart with a 94% target line, two spring dips and a slide below target from August 2026, plus a 3-bullet summary.")

render_explanation("What this shows", """
The pattern SQL and Python share: **SQL for set-based work, Python for logic and visuals**. A SQL cell's result can be referenced in the next Python cell.
Expect two spring dips (suspension season) and a sustained slide below 94% since August 2026.
""")

render_step(3, "Root cause", 15)

PROMPT_5_2 = """Add a root-cause analysis section to this notebook using MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL joined to MEVO_HOL.SILVER.DIM_PRODUCT and DIM_CUSTOMER:

1. Short-shipped units and short value ($) by SHORT_SHIP_REASON and PRODUCT_LINE for the last 4 months of data. Show it as a heatmap or stacked bar.
2. A Pareto chart of SKUs by short-shipped units: which SKUs account for 80% of all short units since August 2026?
3. Short units by supplier (name and country), to show whether one supplier is driving the problem.
4. A drill-down on customer C-1004 (Keystone Fleet Parts Co.): monthly fill rate vs its 95% target, and its top 5 short-shipped SKUs.
5. A markdown cell: "Top 3 root causes of the fill-rate decline" with the supporting numbers.

Run all cells."""

render_prompt("Prompt 5.2", "Fill-Rate Root Cause", PROMPT_5_2)
render_expected("SUPPLIER_DELAY on Wheel Hub Assemblies from Pune Precision Bearings dominates the Pareto, and Keystone's monthly fill rate sits well under 95%.")

render_explanation("What you should find", """
- **SUPPLIER_DELAY** on **Wheel Hub Assemblies** from **Pune Precision Bearings (India)** dominates short units since August 2026.
- **TTX Brake Pads** are a secondary hotspot (demand outpacing supply).
- Keystone's order mix is heavy on hub assemblies and emergency orders, which is why a contracted account is taking the biggest hit.

This is the analysis Supply Chain typically pieces together in Excel. Here it runs live on governed data.
""")

render_step(4, "Optional: At-risk SKUs", 12)

PROMPT_5_3 = """Add an at-risk SKU section to this notebook using MEVO_HOL.GOLD.SKU_STOCK_RISK and MEVO_HOL.SILVER.PURCHASE_ORDERS:

1. Show all HIGH and MEDIUM risk SKUs with available qty, avg weekly demand, weeks of cover, open PO qty and next promised date.
2. In Python, for each SKU compute PROJECTED_STOCKOUT_DATE = today + weeks_of_cover (today = latest order date in the data) and flag GAP_RISK = TRUE when NEXT_PROMISED_DATE is after the projected stockout date, or when there is no open PO.
3. Estimate the fill-rate impact: assume demand continues at the 8-week average and nothing ships during the gap. Compute units at risk and revenue at risk ($) per SKU.
4. Write the result to a table MEVO_HOL.GOLD.SKU_GAP_RISK using Snowpark (session.write_pandas or DataFrame.save_as_table) so the agent and dashboards can use it.
5. Add a markdown cell with the top 5 SKUs Supply Chain should expedite this week.

Run all cells."""

render_prompt("Prompt 5.3", "At-Risk SKUs (Stock vs Demand vs Open POs)", PROMPT_5_3)
render_expected("A table of HIGH and MEDIUM SKUs (mostly MVT-HA hub assemblies, about 1 to 2 weeks of cover) and a new table GOLD.SKU_GAP_RISK.")

render_explanation("Why this matters", """
Mevotech is build-to-stock with 2 to 4 month lead times, so **the fix for fill rate has to start before the order arrives**.
This turns "we were short" into "we're going to be short on these SKUs in 3 weeks unless we expedite". Writing the result back to a Gold table means
it's no longer a one-off analysis. It's a governed dataset that the agent in Session 6 and the dashboard in Session 8 can both use.
""")

render_step(5, "Next-quarter sales forecast", 15)
render_whats_happening("One SQL statement trains a model per product line. Training takes about a minute and the forecast about 30 seconds.")

PROMPT_5_4 = """Add a sales forecasting section to this notebook:

1. Create a view MEVO_HOL.GOLD.WEEKLY_SALES_BY_LINE with weekly ORDERED_VALUE (ordered qty x unit price) by PRODUCT_LINE from MEVO_HOL.SILVER.ORDER_LINES joined to MEVO_HOL.SILVER.DIM_PRODUCT. Cast DATE_TRUNC('week', ORDER_DATE) to TIMESTAMP_NTZ and exclude the final, partial week of data.
2. Train a multi-series SNOWFLAKE.ML.FORECAST model called MEVO_HOL.GOLD.SALES_FORECAST_MODEL on that view (series = PRODUCT_LINE, timestamp = week, target = ORDERED_VALUE).
3. Forecast the next 13 weeks (next quarter) with a 90% prediction interval and save the results to MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR.
4. In Python, plot actuals plus forecast with the interval band for Wheel Hub Assemblies and Control Arms.
5. Show total forecast sales by product line for the next quarter, and call SHOW_EVALUATION_METRICS() on the model.
6. Add a markdown cell explaining what the model does and does not account for (e.g., it learns seasonality from history but doesn't know about supplier delays or price changes unless we add them as features).

Run all cells."""

render_prompt("Prompt 5.4", "Next-Quarter Sales Forecast with ML FORECAST", PROMPT_5_4)
render_expected("SALES_FORECAST_MODEL created, 13 weeks x 7 product lines in SALES_FORECAST_NEXT_QTR, and a chart with an interval band.")
render_troubleshoot([
    ("*input_data is empty*", "A row access policy is hiding rows from the trainer (happens if Session 7 already ran). Build the view from SILVER tables, as the prompt says."),
    ("Timestamp type error", "Ask: *Cast the week column to TIMESTAMP_NTZ and retrain.*"),
    ("A cell fails on a missing package", "Ask CoCo to use only pandas and matplotlib, which ship with notebooks."),
])

render_explanation("Positioning: a sales forecast, not a demand-planning replacement", """
This answers "how much will we sell next quarter by product line?" from history, in one SQL call, with intervals.

It's intentionally **not** the full supply-chain demand plan (that's a separate demand-planning workstream). The building blocks are the same, though:
you can add exogenous features (customer-shared forecasts, promotions, supplier lead times) as extra columns,
or bring your own model with Snowpark ML and the Model Registry.
""")

st.markdown("---")
st.markdown("#### :material/menu_book: Notebook use-case menu for Mevotech")
st.caption("The team asked which business areas notebooks fit. Here are ideas the team can take back, all built on the same pattern you just used.")

c1, c2, c3 = st.columns(3)
with c1:
    with st.container(border=True):
        st.markdown("""**Sales**
- Customer churn / at-risk scoring (order frequency, fill-rate experience, case notes)
- Price elasticity and discount leakage by channel
- Cross-sell: which product lines are bought together by distributors
- Program-group performance vs. rebate tiers""")
with c2:
    with st.container(border=True):
        st.markdown("""**Supply Chain**
- Supplier lead-time variability and on-time scoring
- Safety-stock optimization by SKU and season
- Stockout-risk early warning (Prompt 5.3, productionized)
- Forecast accuracy: planner Excel vs. ML vs. actuals""")
with c3:
    with st.container(border=True):
        st.markdown("""**Finance**
- Fill-rate penalty accrual and forecast by contract
- Margin leakage: freight, emergency orders, credits
- Revenue and gross-profit forecasting by line
- Inventory carrying cost and excess / obsolete stock""")

render_check("""Check Session 5, change nothing: confirm MEVO_HOL.GOLD.SKU_GAP_RISK, MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR and the model MEVO_HOL.GOLD.SALES_FORECAST_MODEL exist, with row counts. PASS or FAIL for each.""")

render_presenter("""
**Timing:** budget 60 min: about 15 min of slides with Michelle, then 45 min hands-on. Steps 3 and 5 are the slowest. Step 4 is optional; skip it unless the room is ahead.

**The line to land:** \"SQL for set-based work, Python for logic and visuals, and none of the data leaves Snowflake.\"
""")

render_key_concepts([
    {"term": "SQL + Python cells", "definition": "Notebook cells can be SQL or Python and pass results to each other, so each step uses whichever language suits it."},
    {"term": "Snowpark DataFrame", "definition": "Lazily evaluated and executed in Snowflake. Call .to_pandas() only on small, aggregated results."},
    {"term": "ML FORECAST", "definition": "A gradient-boosting time-series model with automatic seasonality. It supports multiple series and exogenous features, and returns prediction intervals."},
    {"term": "Write-back", "definition": "Saving notebook results to a table (save_as_table) turns an analysis into a reusable, governed data product."},
])

render_what_you_built([
    "FILL_RATE_ANALYTICS notebook with trend, root cause, at-risk SKU and forecast sections",
    "GOLD.SKU_GAP_RISK: expedite list written back from Python",
    "GOLD.SALES_FORECAST_MODEL + SALES_FORECAST_NEXT_QTR: 13-week forecast by product line",
])
