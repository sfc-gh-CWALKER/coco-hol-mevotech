from pathlib import Path
import streamlit as st
from components import render_credit_tips, render_clue, render_story, render_hero, render_sub, render_prompt, render_explanation, render_expected, render_troubleshoot, render_check, render_catch_up, render_presenter, render_whats_happening, render_step

QS = {
    "ingest": ("Data Ingestion, Transformation & Delivery with CoCo", "https://www.snowflake.com/en/developers/guides/data-ingestion-transformation-delivery-coco/"),
    "rag": ("Building AI Apps: RAG, Text-to-SQL & CoCo", "https://www.snowflake.com/en/developers/guides/accelerate-app-dev-coco/"),
    "fcst_ad": ("ML Functions: Anomaly Detection & Forecasting", "https://www.snowflake.com/en/developers/guides/ml-forecasting-ad/"),
    "fcst_cls": ("Snowflake ML Forecasting and Classification", "https://www.snowflake.com/en/developers/guides/getting-started-with-snowflake-cortex-ml-forecasting-and-classification/"),
    "e2e": ("End-to-End ML Workflow", "https://www.snowflake.com/en/developers/guides/end-to-end-ml-workflow/"),
    "supply": ("Supply Chain Assistant with CoWork", "https://www.snowflake.com/en/developers/guides/supply-chain-assistant-with-cowork/"),
    "agents": ("Building AI Agents with CoCo and CoWork", "https://www.snowflake.com/en/developers/guides/building-ai-agents-with-cortex-code-and-cowork/"),
}
DOCS = "https://docs.snowflake.com/en/user-guide/ml-functions/forecasting"

RESET = """Get my trial account ready for Lab 2, building anything that's missing (safe to rerun):
1. Use role ACCOUNTADMIN. If database MEVO_HOL or table MEVO_HOL.SILVER.ORDER_LINES doesn't exist: create MEVO_HOL (schemas BRONZE, SILVER, GOLD, ANALYTICS), an XSMALL warehouse MEVO_WH (AUTO_SUSPEND 60), stage MEVO_HOL.BRONZE.DATA; using only SQL (no PUT, SnowSQL or CLI), if the stage has fewer than 12 CSVs create API integration MEVO_GIT_API (git_https_api, allowed prefix https://github.com/sfc-gh-cwalker/) and git repository MEVO_HOL.BRONZE.LAB_REPO (origin https://github.com/sfc-gh-cwalker/coco-hol-mevotech.git) and COPY FILES INTO the stage FROM @MEVO_HOL.BRONZE.LAB_REPO/branches/main/workshop_guide/data/ PATTERN '.*[.]csv'; load each into a Bronze table with INFER_SCHEMA and COPY INTO, then build Silver DIM_CUSTOMER (with REGION), DIM_SUPPLIER, DIM_WAREHOUSE, DIM_PRODUCT (with supplier name and country), ORDER_LINES (latest LOAD_TS per LINE_ID, UPPER(TRIM(SKU)), ORDER_DATE, IS_OPEN), INVENTORY_WEEKLY, PURCHASE_ORDERS and FORECAST_MONTHLY.
2. If MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL doesn't exist, build it: one row per shipped order line with ORDER_MONTH, ORDERED_QTY, SHIPPED_QTY, SHORT_QTY, UNIT_PRICE, UNIT_COST, ORDERED_VALUE, SHIPPED_REVENUE, SHORT_VALUE, GROSS_MARGIN, SHORT_SHIP_REASON, joined to DIM_PRODUCT.
3. Show row counts for SILVER.ORDER_LINES, SILVER.FORECAST_MONTHLY and GOLD.FACT_ORDER_LINE_FILL."""

_SERIES = "create view MEVO_HOL.GOLD.MONTHLY_SALES_BY_LINE (PRODUCT_LINE, MONTH = DATE_TRUNC('month', ORDER_DATE)::TIMESTAMP_NTZ, ORDERED_VALUE = SUM(ORDERED_QTY * UNIT_PRICE) from SILVER.ORDER_LINES joined to SILVER.DIM_PRODUCT, excluding the latest partial month) and MEVO_HOL.GOLD.MONTHLY_SALES_TRAIN (all but the last 3 months)"
_BACKTEST = "train SNOWFLAKE.ML.FORECAST MEVO_HOL.GOLD.SALES_BACKTEST_MODEL(INPUT_DATA => TABLE(MEVO_HOL.GOLD.MONTHLY_SALES_TRAIN), SERIES_COLNAME => 'PRODUCT_LINE', TIMESTAMP_COLNAME => 'MONTH', TARGET_COLNAME => 'ORDERED_VALUE') and save CREATE OR REPLACE TABLE MEVO_HOL.GOLD.SALES_BACKTEST AS SELECT * FROM TABLE(MEVO_HOL.GOLD.SALES_BACKTEST_MODEL!FORECAST(FORECASTING_PERIODS => 3, CONFIG_OBJECT => {'prediction_interval': 0.9}))"
_PLAN = "create view MEVO_HOL.GOLD.MONTHLY_SALES_WITH_PLAN (PRODUCT_LINE, MONTH, ORDERED_VALUE, PLANNER_VALUE = SUM(FORECAST_QTY * LIST_PRICE) from SILVER.FORECAST_MONTHLY joined to DIM_PRODUCT, inner-joined on PRODUCT_LINE and MONTH), train SNOWFLAKE.ML.FORECAST MEVO_HOL.GOLD.SALES_PLAN_MODEL on all but its last 3 months, forecast the last 3 months with INPUT_DATA => TABLE(<view of PRODUCT_LINE, MONTH, PLANNER_VALUE for those months>), SERIES_COLNAME => 'PRODUCT_LINE', TIMESTAMP_COLNAME => 'MONTH', and save it to MEVO_HOL.GOLD.SALES_PLAN_BACKTEST"
_FINAL = "train MEVO_HOL.GOLD.SALES_FORECAST_MODEL on all of MONTHLY_SALES_WITH_PLAN, forecast every planner month after the last month of actuals (Dec 2026 to Mar 2027) with a 90% interval, and save it as MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR (PRODUCT_LINE, FORECAST_MONTH, FORECAST_VALUE, LOWER_BOUND, UPPER_BOUND)"

CU_3 = f"Catch me up to the end of Lab 2 Step 3 (use ACCOUNTADMIN): {_SERIES}; then {_BACKTEST}. Show the forecast rows."
CU_4 = f"Catch me up to the end of Lab 2 Step 4: if MEVO_HOL.GOLD.SALES_BACKTEST doesn't exist, first {_SERIES} and {_BACKTEST}. Then show MAPE per product line for the ML backtest and for the planner forecast (SUM(FORECAST_QTY * LIST_PRICE) from SILVER.FORECAST_MONTHLY) against actuals for the 3 holdout months, side by side."
CU_5 = f"Catch me up to the end of Lab 2 Step 5: if MEVO_HOL.GOLD.MONTHLY_SALES_BY_LINE doesn't exist, first {_SERIES} and {_BACKTEST}. Then {_PLAN}. Show MAPE for ML only, ML + planner and planner only, per product line."
CU_6 = f"Catch me up to the end of Lab 2 Step 6: if MEVO_HOL.GOLD.MONTHLY_SALES_WITH_PLAN doesn't exist, first create it as described in Step 5. Then {_FINAL}. Show the Q1 2027 total by product line."
CU_7 = f"Catch me up to the end of Lab 2: make sure MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR exists (if not: {_FINAL}, building MONTHLY_SALES_WITH_PLAN first if needed). If semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV or agent MEVO_FILL_RATE_AGENT is missing, run Lab 1's Step 6 catch-up first. Then do Prompt L2.7."


def based_on(*keys):
    links = " · ".join(f"[{QS[k][0]}]({QS[k][1]})" for k in keys)
    st.caption(f":material/menu_book: Based on the quickstart: {links}")


def why(text):
    st.markdown(f":material/help: **Why this step:** {text}")


def story(why_text, how_text, means_text):
    render_story(why_text, how_text, means_text)


def look(prompt_id, title, text):
    """Optional read-only prompt to view the data or output CoCo just built (collapsed to save credits)."""
    with st.expander(f":material/visibility: Optional · Look at the output: {title} (uses AI credits)"):
        render_prompt(prompt_id, f"Look at the output: {title}", text)


render_hero(
    "Hands-on Lab 2 · Afternoon",
    "Predict Next Quarter's Sales",
    "A notebook on the same governed data: find the root cause of the fill-rate slide, then forecast Q1 2027, <b>prove it against the planners' Excel</b>, and hand it to the assistant.",
    ["⏱ <b>2:00</b> to 3:00", "📓 SQL + Python notebook", "📈 SNOWFLAKE.ML.FORECAST", "🆚 ML vs planners", "🤝 ML + planners", "📊 Forecast tab on the dashboard"],
)

st.info("""**The story for the afternoon.** This morning you built governed Gold data and an assistant that explains the past. Finance's question is *how much will we sell next quarter?*, and today planners answer it in Excel.
In this lab you analyse fill rate in a notebook, train a forecast in one SQL call, **test it fairly against the planners' Excel forecast**, combine the two, and hand the result to this morning's agent.
Same database (MEVO_HOL), same tables, same semantic view.""")

render_credit_tips()

with st.container(border=True):
    st.markdown("""**:material/checklist: What Gurvinder asked for, and where this lab covers it**

| Ask | Lab 2 step |
|---|---|
| Notebooks with Python and SQL | 0 to 2 (SQL and Python cells side by side) |
| Use cases by business area | 2 (Supply Chain: root cause by reason, line, supplier), 4 to 6 (Finance: next-quarter sales); more ideas in the Session 5 reference module |
| An ML model on sales data: next quarter's sales | 3 to 6 (train, test on a held-out quarter, beat or join the planners, forecast Q1 2027) |
| An agent on sales data | 7 (the morning's agent answers questions about the forecast) |
""")

with st.container(border=True):
    st.markdown("**:material/restart_alt: Lab 1 didn't finish, or this is a fresh account?** Run this first. It builds only what Lab 2 needs (data, Silver and the Gold fact table) and skips anything that already exists.")
    st.code(RESET, language="text", wrap_lines=True)
    st.caption("Every step below also has its own **Catch me up** prompt.")

st.markdown("""
| # | Step | Time | Quickstart it's based on |
|---|---|---|---|
| 0 | Create the notebook | 3 min | Data Ingestion & Delivery; RAG & Text-to-SQL (notebook pattern) |
| 1 | Fill-rate trend (SQL + Python) | 6 min | Data Ingestion & Delivery |
| 2 | Root cause by reason, line and supplier | 8 min | Data Ingestion & Delivery |
| 3 | Monthly sales series and a fair holdout test | 10 min | ML Forecasting & Anomaly Detection; ML Forecasting & Classification |
| 4 | Evaluate: ML vs the planners' Excel forecast | 7 min | ML Forecasting & Classification |
| 5 | Combine them: the planner forecast as a feature | 9 min | ML Forecasting & Anomaly Detection |
| 6 | Forecast Q1 2027 and save it to Gold | 6 min | ML Forecasting & Anomaly Detection |
| 7 | Close the loop: ask the agent about the forecast | 6 min | Building AI Agents; Supply Chain Assistant |
| 8 | Add a Forecast tab to the morning's dashboard | 5 min | Getting Started with Snowflake Dashboards |
| | **Total** | **60 min** | Stretch goals at the bottom |

Times are from the dry run: the four model trainings took about 6 minutes of compute in total; the rest is CoCo writing cells and you reading the results. The *Look at the output* prompts are short and read-only.
""")

render_presenter("""
**Run of show:** Michelle introduces the ML lifecycle (1:00 to 2:00), then this lab. Steps 3 to 5 are the heart of it, so protect that time: if the room is behind after Step 2, skip straight to Step 3.

**Checkpoints:** 2:09 trend chart · 2:17 root cause · 2:27 first forecast trained · 2:34 ML vs planner table · 2:43 combined model · 2:49 Q1 2027 saved · 2:55 agent answers about Q1 · 3:00 Forecast tab on the dashboard.

**Numbers from the dry run (demo account, Dec 2026 data):**

| Model (holdout = Sep to Nov 2026) | Control Arms | TTX Brake Pads | Stabilizer Links | Wheel Hub |
|---|---|---|---|---|
| Weekly ML | 49% | 55% | 91% | 28% |
| Monthly ML | 5.7% | 14.9% | 81% | 23% |
| Planner Excel | 11.0% | 10.9% | 12.5% | 7.5% |
| ML + planner feature | 8.7% | **1.8%** | **7.3%** | 9.8% |

**The line to land:** "ML doesn't replace your planners. It learns from their forecast and history together, and you can prove when it helps."
""")

# ---------------------------------------------------------------- Step 0
st.markdown("---")
render_step(0, "Create the notebook", 3)
based_on("ingest", "rag")
story(
    "Gurvinder asked for **notebooks with Python and SQL**. Analysts and data scientists need a place to explore, chart and model data, without exporting it to a laptop.",
    """- **Snowflake Notebooks** run inside Snowsight Workspaces, next to the data. SQL cells and Python cells sit side by side, and a SQL cell's result is a pandas DataFrame the next Python cell can use.
- The notebook runs as **your role**, so this morning's masking and row access policies still apply.
- **CoCo in the workspace** writes and runs the cells for you, and you can read and edit every line.""",
    """The fill-rate analysis and the sales forecast live in **one governed, shareable notebook** instead of an Excel workbook on someone's drive. Anyone on the BI team can rerun it next month and get the same answer.""",
)
with st.container(border=True):
    st.markdown("""In Snowsight go to **Projects, then Workspaces, then + Add new, then Notebook**. Name it `FILL_RATE_ANALYTICS`, choose warehouse `MEVO_WH`, and use role **ACCOUNTADMIN** (or your lab role).
Open the **Cortex Code** panel in the workspace. Each prompt below asks CoCo to write and run cells in this notebook.

:material/lightbulb: Read the code CoCo writes. The goal is for the team to leave knowing *how* SQL and Python work together here.""")
render_troubleshoot([
    ("No rows / *input_data is empty* later on", "Lab 1's row access policy is filtering rows for your role. Use ACCOUNTADMIN or MEVO_FINANCE, and build the series from SILVER tables as the prompts say."),
])

# ---------------------------------------------------------------- Step 1
st.markdown("---")
render_step(1, "Fill-rate trend (SQL + Python)", 6)
based_on("ingest")
story(
    "Before forecasting anything, see the trend you're trying to explain. This step also teaches the pattern the whole lab uses.",
    """- **SQL for set-based work:** a SQL cell aggregates FACT_ORDER_LINE_FILL by month in the warehouse, so only 24 rows come back, not 4,400.
- **Python for logic and visuals:** the next cell takes that result as a DataFrame and draws the chart with matplotlib.
- A **markdown** cell holds the written takeaway, so the notebook reads like a report.""",
    """This is the same chart from Lab 1 Step 3, now in a notebook the team can extend: add a warehouse filter, a customer drill-down or a forecast line, without rebuilding anything.""",
)
render_prompt("Prompt L2.1", "Set Up & Fill-Rate Trend", """In this notebook, using data in MEVO_HOL.GOLD:

1. PYTHON cell: get the active Snowpark session; set context to MEVO_HOL.GOLD
   and warehouse MEVO_WH

2. SQL cell: network fill rate by month from FACT_ORDER_LINE_FILL
   - FILL_RATE = SUM(SHIPPED_QTY) / SUM(ORDERED_QTY)
   - plus ordered units and shipped revenue

3. PYTHON cell: line chart of monthly fill rate
   - horizontal 94% target line
   - highlight months below target

4. MARKDOWN cell: summarise the trend in 3 bullets

Run all cells.""")
render_expected("A line chart with a 94% target line: a spring dip (88.5% in April), a summer recovery, then a slide below target from August to 89.3% in November, plus a 3-bullet summary.")
st.image(str(Path(__file__).parent.parent / "static" / "fill_rate_by_month_2026.png"), caption="Your chart should look like this (2026 shown). Same data as Lab 1, Step 3.")

render_clue("The notebook shows the same story as this morning: the slide below 94% starts in August. Now dig into <b>which SKUs and suppliers</b> are behind it.", "92.1%", "since Aug")

# ---------------------------------------------------------------- Step 2
st.markdown("---")
render_step(2, "Root cause by reason, line and supplier", 8)
based_on("ingest")
story(
    "Fill rate fell from August. Before predicting next quarter, Supply Chain needs to know **why**, because the same causes will drive the forecast.",
    """- **Stacked bar:** short units and short value by SHORT_SHIP_REASON and PRODUCT_LINE, so you see which reasons hit which lines.
- **Pareto:** SKUs sorted by short units with a running total, so you see the handful of SKUs that make up 80% of the problem.
- **By supplier:** joins to DIM_PRODUCT for supplier name and country, which links shortages to the supply side.""",
    """This is the analysis Supply Chain pieces together in Excel each month. Here it's live, repeatable and governed, and it points straight at **which SKUs to expedite and which suppliers to call**. It's the same root cause the agent gave for Keystone this morning, now with the full picture.""",
)
render_prompt("Prompt L2.2", "Fill-Rate Root Cause", """Add a root-cause section using MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL
joined to MEVO_HOL.SILVER.DIM_PRODUCT. Since August 2026:

1. Stacked bar: short-shipped units and short value ($)
   by SHORT_SHIP_REASON and PRODUCT_LINE

2. Pareto chart: SKUs by short-shipped units (which SKUs make up 80%)

3. Short units by supplier (name and country)

4. MARKDOWN cell: "Top 3 root causes of the fill-rate decline"
   with the supporting numbers

Run all cells.""")
render_expected("Stockouts and supplier delays on Wheel Hub Assemblies dominate, with Pune Precision Bearings (India) the biggest supplier contributor and TTX Brake Pads a secondary hotspot. A small number of SKUs make up most of the shorts.")
look("Prompt L2.2b", "Drill into the top SKU", """Read-only. For the SKU with the most short-shipped units since August 2026, show:
- its product line, supplier and RISK_TIER from MEVO_HOL.GOLD.SKU_STOCK_RISK
- weekly ordered vs shipped units for the last 12 weeks
- any open purchase orders and their promised dates from SILVER.PURCHASE_ORDERS

Then one sentence: is supply arriving in time?""")

render_clue("<b>The root cause, quantified:</b> one supplier, <b>Pune Precision Bearings</b>, drives about <b>46%</b> of short-shipped units since August, mostly on Wheel Hub Assemblies. Fixing that line alone takes the network to <b>95.3%</b>.", "46%", "of shorts, one supplier")

# ---------------------------------------------------------------- Step 3
st.markdown("---")
render_step(3, "Monthly sales series and a fair holdout test", 10)
based_on("fcst_ad", "fcst_cls")
story(
    "Finance's question is **how much will we sell next quarter?** Before trusting any forecast, test it the way you'd test a planner: **hide the last quarter, forecast it, and compare with what actually happened.**",
    """- **The series:** one row per product line per month, with ordered value ($). Ordered value, not shipped, because we want *demand*, not what stock allowed us to ship.
- **The holdout:** the training view drops the last 3 months (September to November 2026). The model never sees them, so the test is fair.
- **SNOWFLAKE.ML.FORECAST** is one SQL statement. It trains **one model per product line** (multi-series) with gradient boosting and automatic trend and seasonality. `!FORECAST` returns a forecast plus a 90% prediction interval.""",
    """No data-science team or separate ML platform needed: a BI analyst can train and test a demand forecast in SQL, on governed data, in minutes. And the holdout test means you can show Finance **how accurate it is** before anyone relies on it.""",
)
render_whats_happening("Training takes about 30 to 90 seconds. One model is trained per product line (multi-series), with automatic seasonality.")
render_prompt("Prompt L2.3", "Build the Series, Hold Out a Quarter and Train", f"""Add a forecasting section. Use exactly the syntax below (don't look it up).
Everything uses CREATE OR REPLACE, so it's safe to rerun.

1. VIEW MEVO_HOL.GOLD.MONTHLY_SALES_BY_LINE
   - PRODUCT_LINE
   - MONTH = DATE_TRUNC('month', ORDER_DATE)::TIMESTAMP_NTZ
   - ORDERED_VALUE = SUM(ORDERED_QTY * UNIT_PRICE)
   - from MEVO_HOL.SILVER.ORDER_LINES joined to MEVO_HOL.SILVER.DIM_PRODUCT on SKU
   - exclude the latest (partial) month

2. VIEW MEVO_HOL.GOLD.MONTHLY_SALES_TRAIN
   - every month except the last 3 (the holdout quarter)

3. TRAIN
   CREATE OR REPLACE SNOWFLAKE.ML.FORECAST MEVO_HOL.GOLD.SALES_BACKTEST_MODEL(
     INPUT_DATA => TABLE(MEVO_HOL.GOLD.MONTHLY_SALES_TRAIN),
     SERIES_COLNAME => 'PRODUCT_LINE',
     TIMESTAMP_COLNAME => 'MONTH',
     TARGET_COLNAME => 'ORDERED_VALUE')

4. FORECAST 3 periods (90% interval) and save:
   CREATE OR REPLACE TABLE MEVO_HOL.GOLD.SALES_BACKTEST AS
   SELECT * FROM TABLE(MEVO_HOL.GOLD.SALES_BACKTEST_MODEL!FORECAST(
     FORECASTING_PERIODS => 3, CONFIG_OBJECT => {{'prediction_interval': 0.9}}))

5. PYTHON: plot actuals vs forecast, with the interval band,
   for Control Arms and Wheel Hub Assemblies

Run all cells.""")
render_expected("23 months of history per product line, a trained SALES_BACKTEST_MODEL, 21 forecast rows (7 lines x 3 months) and two charts with an interval band.")
look("Prompt L2.3b", "What did the model produce?", """Read-only.
1. Show MONTHLY_SALES_BY_LINE: months per product line, first and last month
2. Show the 21 rows of GOLD.SALES_BACKTEST (series, month, forecast, lower, upper)
3. SHOW SNOWFLAKE.ML.FORECAST IN SCHEMA MEVO_HOL.GOLD

Explain in 3 bullets what the lower and upper bounds mean for a planner.""")
render_explanation("Why monthly, not weekly?", """In the dry run, a **weekly** model was 28% to 91% off, because a single week holds only a handful of large distributor orders, which is mostly noise.
Aggregating to **monthly** cut the error on Control Arms to about 6%. Choosing the right grain is often the biggest accuracy win, and it costs nothing.

**How it works:** SNOWFLAKE.ML.FORECAST uses gradient boosting with automatic trend and seasonality. Each product line is a separate series. It needs at least 12 points per series; we have 23 months. (Quickstart: *ML Forecasting & Anomaly Detection*, multi-series section.)""")
render_troubleshoot([
    ("Timestamp type error", "Ask: *Cast MONTH to TIMESTAMP_NTZ and retrain.*"),
    ("Unknown function or syntax with SYSTEM$REFERENCE", "The older quickstarts use SYSTEM$REFERENCE. The current syntax is INPUT_DATA => TABLE(view_name)."),
    ("A cell fails on a missing package", "Ask CoCo to use only pandas and matplotlib, which ship with notebooks."),
])
render_catch_up(CU_3)

# ---------------------------------------------------------------- Step 4
st.markdown("---")
render_step(4, "Evaluate: ML vs the planners' Excel forecast", 7)
based_on("fcst_cls")
story(
    "Accuracy only means something next to the **current process**. Mevotech's planners already forecast in Excel (it's in SILVER.FORECAST_MONTHLY), so score both against the same held-out quarter.",
    """- **MAPE** (mean absolute percentage error) is the average % miss. 10% means the forecast was off by a tenth, on average.
- `!SHOW_EVALUATION_METRICS()` gives the model's own cross-validation scores on its training data.
- The **holdout comparison** is the one to trust: ML forecast vs planner forecast vs what actually happened, for September to November.""",
    """An honest answer for Finance and the planners: **where ML already beats the spreadsheet, and where people still know better**. That builds trust, instead of a black box that's either accepted or ignored.""",
)
render_prompt("Prompt L2.4", "Score ML Against the Planner Forecast", """Add an evaluation section:

1. Call MEVO_HOL.GOLD.SALES_BACKTEST_MODEL!SHOW_EVALUATION_METRICS()
   and show MAPE per product line

2. PLANNER FORECAST by product line and month:
   SUM(FORECAST_QTY * LIST_PRICE) from MEVO_HOL.SILVER.FORECAST_MONTHLY
   joined to SILVER.DIM_PRODUCT

3. HOLDOUT SCORE: for the 3 holdout months, MAPE per product line, side by side:
   - ML forecast (GOLD.SALES_BACKTEST) vs actual ORDERED_VALUE
   - planner forecast vs actual ORDERED_VALUE
   (actuals from GOLD.MONTHLY_SALES_BY_LINE)

4. Grouped bar chart of both, plus a MARKDOWN cell:
   where does ML win, where do the planners win, and why?

Run all cells.""")
render_expected("ML wins on Control Arms (about 6% vs 11%). The planners win on most other lines (about 7% to 17%), because their Excel includes knowledge the sales history doesn't, like supplier issues and customer commitments.")
render_explanation("Reading the metrics", """
- **MAPE:** average % error. Lower is better.
- **SHOW_EVALUATION_METRICS** uses cross-validation inside the training data. Your holdout test uses data the model never saw, so it's the one to trust.
- **COVERAGE_INTERVAL:** how often actuals fell inside the prediction band. Low coverage means the band is too narrow.

An honest result here (planners win on most lines) is a good thing: it sets up the next step.""")
render_catch_up(CU_4)

render_clue("<b>Can we trust a forecast to plan the fix?</b> On its own, ML only wins on some lines. The planners know things the history doesn't, like supplier problems and customer commitments.", "", "", "⚖️")

# ---------------------------------------------------------------- Step 5
st.markdown("---")
render_step(5, "Combine them: the planner forecast as a feature", 9)
based_on("fcst_ad")
story(
    "Step 4 showed the planners know things the history doesn't (supplier issues, customer commitments), and the model knows patterns the planners miss. So **use both**.",
    """- SNOWFLAKE.ML.FORECAST accepts extra columns, called **exogenous features**. Any column besides series, timestamp and target is used as a feature automatically.
- We add **PLANNER_VALUE** (the Excel forecast in dollars) to each month. The model learns, per product line, how much to trust it.
- To forecast, you pass the **future** planner values through `INPUT_DATA`. `!EXPLAIN_FEATURE_IMPORTANCE()` shows how much the planner number mattered.""",
    """This is the pitch for Mevotech's demand planning: **ML plus your planners, not ML instead of them.** The planners keep their judgement, and the model makes it more accurate, with a measured improvement you can show (TTX Brake Pads went from about 11% error to about 2% in the dry run).""",
)
render_prompt("Prompt L2.5", "Train with the Planner Forecast as a Feature", """Add a section "ML + planner":

1. VIEW MEVO_HOL.GOLD.MONTHLY_SALES_WITH_PLAN (CREATE OR REPLACE)
   - PRODUCT_LINE, MONTH, ORDERED_VALUE
   - PLANNER_VALUE = the planner forecast by line and month from Step 4
   - joined on PRODUCT_LINE and MONTH

2. SPLIT it the same way:
   - training rows = all but the last 3 months
   - a features view for the last 3 months with only PRODUCT_LINE, MONTH, PLANNER_VALUE

3. TRAIN CREATE OR REPLACE SNOWFLAKE.ML.FORECAST MEVO_HOL.GOLD.SALES_PLAN_MODEL
   on the training rows (series PRODUCT_LINE, timestamp MONTH, target ORDERED_VALUE).
   PLANNER_VALUE is picked up automatically as a feature.

4. FORECAST with
   INPUT_DATA => TABLE(<features view>),
   SERIES_COLNAME => 'PRODUCT_LINE', TIMESTAMP_COLNAME => 'MONTH',
   CONFIG_OBJECT => {'prediction_interval': 0.9}
   and save it to MEVO_HOL.GOLD.SALES_PLAN_BACKTEST

5. COMPARE: MAPE per product line in three columns:
   ML only | ML + planner | planner only
   Then call SALES_PLAN_MODEL!EXPLAIN_FEATURE_IMPORTANCE().

Run all cells.""")
render_expected("ML + planner is best on TTX Brake Pads (about 2% vs 11% for the planners) and Stabilizer Links (about 7% vs 12.5%), and PLANNER_VALUE ranks as the top feature.")
look("Prompt L2.5b", "Pick the best model per line", """Read-only. From the three-way MAPE comparison, make a table:
PRODUCT_LINE | best approach | its MAPE | how much better than the planners (points).
Then recommend in 3 bullets which approach Mevotech should use for each line, and why.""")
render_explanation("What you just did", """This is the pattern for demand planning at Mevotech: **keep the planners' knowledge, add the model's memory**. Next steps the team could try, using the same pattern:
- More features: open PO quantity, supplier lead time, promotions, price changes.
- Per-SKU forecasts for the top 50 SKUs (SERIES_COLNAME on SKU).
- Retrain weekly with a task (see the stretch goals).""")
render_catch_up(CU_5)

render_clue("<b>ML plus the planners beats either alone</b> on the lines that hurt: TTX Brake Pads goes from about 11% error to about 2%. A forecast good enough to size the Wheel Hub safety stock for Q1.", "~2%", "error, ML + planners")

# ---------------------------------------------------------------- Step 6
st.markdown("---")
render_step(6, "Forecast Q1 2027 and save it to Gold", 6)
based_on("fcst_ad")
story(
    "The holdout was only for testing. Now retrain on **all** history and forecast the real next quarter.",
    """- **SALES_FORECAST_MODEL** trains on every month of actuals plus the planner feature.
- The **future features** view carries the planners' numbers for December 2026 to March 2027, which is how the model knows what the planners expect.
- The result is saved as a **Gold table** (SALES_FORECAST_NEXT_QTR) with a forecast and a 90% range per line and month, ready for the semantic view, the agent and the dashboard.""",
    """Finance gets a **Q1 2027 sales forecast by product line, with a range**, built on governed data and refreshable on demand. The range matters: a wide band on Wheel Hub tells Supply Chain to hold more safety stock there.""",
)
render_prompt("Prompt L2.6", "Final Model and Q1 2027 Forecast", """Add a final section:

1. TRAIN CREATE OR REPLACE SNOWFLAKE.ML.FORECAST MEVO_HOL.GOLD.SALES_FORECAST_MODEL
   on all rows of MEVO_HOL.GOLD.MONTHLY_SALES_WITH_PLAN (same columns as Step 5)

2. FUTURE FEATURES VIEW: PRODUCT_LINE, MONTH, PLANNER_VALUE for every planner month
   after the last month of actuals (December 2026 to March 2027)

3. FORECAST with that view and a 90% interval, and save it:
   CREATE OR REPLACE TABLE MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR
   - columns PRODUCT_LINE, FORECAST_MONTH, FORECAST_VALUE, LOWER_BOUND, UPPER_BOUND
   - a COMMENT on the table

4. Show total Q1 2027 (January to March) forecast by product line
   next to Q1 2026 actuals, and chart it

Run all cells.""")
render_expected("SALES_FORECAST_NEXT_QTR with 28 rows (7 lines x 4 months). Control Arms leads Q1 2027 at about $3.6M, and Wheel Hub Assemblies has the widest range.")
look("Prompt L2.6b", "Read the forecast table", """Read-only. Show MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR for January to March 2027 as a pivot:
product lines as rows, months as columns, forecast values in $K.
Add a column for the range (upper minus lower) as a % of the forecast, and flag any line over 50%.""")
render_explanation("Talk track: read the forecast critically", "Some lines (Wheel Hub, TTX) come out well below recent quarters because the planners' future numbers pull them down. Ask the room: *is that a real planned reduction, or a stale Excel tab?* That conversation is exactly why the forecast belongs in governed data that everyone can see.")
render_catch_up(CU_6)

render_clue("<b>Q1 2027 is forecast</b> by product line with a range. A wide range on Wheel Hub means carrying more safety stock there, which is exactly the line we need to fix.", "", "", "📈")

# ---------------------------------------------------------------- Step 7
st.markdown("---")
render_step(7, "Close the loop: ask the agent about the forecast", 6)
based_on("agents", "supply")
story(
    "This joins the two labs. The forecast is only useful if Finance and Supply Chain can ask about it where they already work: **CoWork and this morning's agent**.",
    """- Add SALES_FORECAST_NEXT_QTR to the **same semantic view** as a standalone table (no relationship needed), with a FORECAST_SALES metric and synonyms like *next quarter*.
- The agent already uses that semantic view, so it can answer forecast questions **with no change to the agent**.
- Grants give both business roles access, and this morning's policies still apply to everything else.""",
    """One assistant now answers **what happened, why, and what's next**: *Control Arms is our biggest line next quarter. Is its fill rate on target, and are any of its SKUs at risk?* That's a question that used to need three reports and a meeting.""",
)
render_prompt("Prompt L2.7", "Add the Forecast to the Semantic View and Ask the Agent", """1. ADD THE FORECAST to semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV
   (CREATE OR REPLACE with everything it already has, plus the forecast;
   if the forecast table is already in it, keep it once)
   - table MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR
   - dimensions PRODUCT_LINE, FORECAST_MONTH
   - facts FORECAST_VALUE, LOWER_BOUND, UPPER_BOUND
   - metric FORECAST_SALES = SUM(FORECAST_VALUE)
   - synonyms "forecast", "next quarter" for FORECAST_SALES
   - instruction: "next quarter" means January to March 2027
   - GRANT SELECT on the table to MEVO_FINANCE and MEVO_SUPPLY_CHAIN

2. ASK MEVO_FILL_RATE_AGENT:
   "What is the sales forecast for next quarter by product line, and which line has
   the widest range of uncertainty?"

3. ASK:
   "Control Arms is our biggest line next quarter. What's its fill rate this month
   and are any Control Arm SKUs at stock risk?"

Show the answers and the tools used.""")
render_expected("The agent answers the forecast question from the new table, then combines forecast, fill rate and stock risk in one answer. Try the same question in CoWork as MEVO_FINANCE.")
render_catch_up(CU_7)

# ---------------------------------------------------------------- Step 8
st.markdown("---")
render_step(8, "Add a Forecast tab to the morning's dashboard", 5)
st.caption(":material/menu_book: Docs: [Snowflake Dashboards](https://docs.snowflake.com/en/user-guide/snowflake-dashboards)")
story(
    "Leadership's Monday review should show **next quarter**, not just last month. The dashboard from Lab 3 Part A gets the forecast, without a new report.",
    """- In Snowsight Workspaces, the `/dashboard` skill edits the existing `.dash` file and adds a **Forecast** tab. Filters set on one tab carry over to the others.
- Tiles query the **semantic view**, so they use the same FORECAST_SALES metric the agent just used.
- **Publishing** updates the shared artifact, so everyone you shared it with this morning sees the new tab in CoWork.""",
    """Fill rate, penalty exposure and the Q1 forecast sit in **one place leadership opens every week**, all on the same governed definitions, and anyone can ask a follow-up on a tile in CoWork.""",
)
render_prompt("Prompt L2.8", "Add a Forecast Tab to This Morning's Dashboard", """/dashboard Open the "Mevotech Fill Rate" dashboard from Lab 3 and add a tab "Forecast":

- BAR CHART: Q1 2027 FORECAST_SALES by PRODUCT_LINE, with LOWER_BOUND and UPPER_BOUND
  as error bars, from MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV
- SCORECARD: total forecast sales for January to March 2027
- TABLE: FORECAST_MONTH x PRODUCT_LINE with the forecast and the bounds

Keep the existing Overview tab, then publish the change to the shared artifact.""")
render_expected("The shared dashboard gets a Forecast tab. Open it in CoWork and ask: *Which line has the widest forecast range, and is it also below fill-rate target?*")

render_clue("<b>The loop is closed:</b> the same agent now answers <i>what happened, why, and what's next</i>, and the dashboard has a Forecast tab. Mevotech can watch the Wheel Hub fix land month by month.", "", "", "🔁")

# ---------------------------------------------------------------- Stretch
st.markdown("---")
st.markdown("### :material/rocket_launch: Stretch goals")
with st.expander("At-risk SKUs: stock vs demand vs open POs (Supply Chain)"):
    st.code("""Add an at-risk SKU section using MEVO_HOL.GOLD.SKU_STOCK_RISK and MEVO_HOL.SILVER.PURCHASE_ORDERS: for HIGH and MEDIUM SKUs compute PROJECTED_STOCKOUT_DATE = today + weeks_of_cover (today = latest order date) and GAP_RISK = TRUE when the next promised PO date is after it or there is no open PO. Estimate units and revenue at risk, write the result to MEVO_HOL.GOLD.SKU_GAP_RISK with save_as_table, and list the top 5 SKUs to expedite.""", language="text", wrap_lines=True)
    st.caption("Based on the Lab's own data model; pairs with the Supply Chain Assistant quickstart.")
with st.expander("Anomaly detection on daily orders"):
    st.code("""Create a view of daily ORDERED_VALUE by PRODUCT_LINE from SILVER.ORDER_LINES, train SNOWFLAKE.ML.ANOMALY_DETECTION on all but the last 30 days, run !DETECT_ANOMALIES on the last 30 days with a 0.95 prediction interval, and chart the anomalies.""", language="text", wrap_lines=True)
    st.caption(f"Based on: [{QS['fcst_ad'][0]}]({QS['fcst_ad'][1]})")
with st.expander("Retrain automatically every Monday"):
    st.code("""Create a stored procedure that rebuilds MEVO_HOL.GOLD.SALES_FORECAST_MODEL and SALES_FORECAST_NEXT_QTR, and a task on MEVO_WH with CRON '0 6 * * 1 America/Toronto' that calls it. Leave the task suspended.""", language="text", wrap_lines=True)
    st.caption(f"Based on: [{QS['fcst_cls'][0]}]({QS['fcst_cls'][1]}) (scheduling section)")
with st.expander("Bring your own model: XGBoost, Model Registry, explainability"):
    st.markdown(f"For custom models (for example a churn or short-ship classifier) the path is Snowpark ML, then the **Model Registry**, then SHAP explanations and model monitors. It needs Container Runtime notebooks and a compute pool. See [{QS['e2e'][0]}]({QS['e2e'][1]}) and Michelle's session.")

render_check("""Check Lab 2, change nothing: confirm in MEVO_HOL.GOLD the views MONTHLY_SALES_BY_LINE and MONTHLY_SALES_WITH_PLAN, the models SALES_BACKTEST_MODEL, SALES_PLAN_MODEL and SALES_FORECAST_MODEL (SHOW SNOWFLAKE.ML.FORECAST IN SCHEMA MEVO_HOL.GOLD), and table SALES_FORECAST_NEXT_QTR with its row count. Also confirm MEVO_FILL_RATE_SV includes SALES_FORECAST_NEXT_QTR. PASS or FAIL for each.""")

st.success(""":material/arrow_forward: **At 3:00 PM:** we take what you built today to the business: CoWork, Cortex Sense and Snowflake Dashboards on the same governed data, including this forecast.""")
