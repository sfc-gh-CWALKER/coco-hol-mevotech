from pathlib import Path
import streamlit as st
from components import render_credit_tips, render_clue, render_story, render_hero, render_sub, render_prompt, render_explanation, render_expected, render_troubleshoot, render_check, render_catch_up, render_whats_happening, render_step, render_model_tip, render_findings, render_before_after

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

RESET = """Get my trial account ready for Lab 3, building anything that's missing (safe to rerun):
1. Use role ACCOUNTADMIN. If database MEVO_HOL or table MEVO_HOL.SILVER.ORDER_LINES doesn't exist: create MEVO_HOL (schemas BRONZE, SILVER, GOLD, ANALYTICS), a STANDARD Gen 1 XSMALL warehouse MEVO_WH (CREATE OR ALTER WAREHOUSE with WAREHOUSE_TYPE = STANDARD, GENERATION = '1', AUTO_SUSPEND 60, never adaptive), stage MEVO_HOL.BRONZE.DATA; using only SQL (no PUT, SnowSQL or CLI), if the stage has fewer than 12 CSVs create API integration MEVO_GIT_API (git_https_api, allowed prefix https://github.com/sfc-gh-cwalker/) and git repository MEVO_HOL.BRONZE.LAB_REPO (origin https://github.com/sfc-gh-cwalker/coco-hol-mevotech.git) and COPY FILES INTO the stage FROM @MEVO_HOL.BRONZE.LAB_REPO/branches/main/workshop_guide/data/ PATTERN '.*[.]csv'; load each into a Bronze table with INFER_SCHEMA and COPY INTO, then build Silver DIM_CUSTOMER (with REGION), DIM_SUPPLIER, DIM_WAREHOUSE, DIM_PRODUCT (with supplier name and country), ORDER_LINES (latest LOAD_TS per LINE_ID, UPPER(TRIM(SKU)), ORDER_DATE, IS_OPEN), INVENTORY_WEEKLY, PURCHASE_ORDERS and FORECAST_MONTHLY.
2. If MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL doesn't exist, build it: one row per shipped order line with ORDER_MONTH, ORDERED_QTY, SHIPPED_QTY, SHORT_QTY, UNIT_PRICE, UNIT_COST, ORDERED_VALUE, SHIPPED_REVENUE, SHORT_VALUE, GROSS_MARGIN, SHORT_SHIP_REASON, joined to DIM_PRODUCT.
3. Show row counts for SILVER.ORDER_LINES, SILVER.FORECAST_MONTHLY and GOLD.FACT_ORDER_LINE_FILL."""

_SERIES = "create view MEVO_HOL.GOLD.MONTHLY_SALES_BY_LINE (PRODUCT_LINE, MONTH = DATE_TRUNC('month', ORDER_DATE)::TIMESTAMP_NTZ, ORDERED_VALUE = SUM(ORDERED_QTY * UNIT_PRICE) from SILVER.ORDER_LINES joined to SILVER.DIM_PRODUCT, excluding the latest partial month) and MEVO_HOL.GOLD.MONTHLY_SALES_TRAIN (all but the last 3 months)"
_BACKTEST = "train SNOWFLAKE.ML.FORECAST MEVO_HOL.GOLD.SALES_BACKTEST_MODEL(INPUT_DATA => TABLE(MEVO_HOL.GOLD.MONTHLY_SALES_TRAIN), SERIES_COLNAME => 'PRODUCT_LINE', TIMESTAMP_COLNAME => 'MONTH', TARGET_COLNAME => 'ORDERED_VALUE') and save CREATE OR REPLACE TABLE MEVO_HOL.GOLD.SALES_BACKTEST AS SELECT * FROM TABLE(MEVO_HOL.GOLD.SALES_BACKTEST_MODEL!FORECAST(FORECASTING_PERIODS => 3, CONFIG_OBJECT => {'prediction_interval': 0.9}))"
_PLAN = "create view MEVO_HOL.GOLD.MONTHLY_SALES_WITH_PLAN (PRODUCT_LINE, MONTH, ORDERED_VALUE, PLANNER_VALUE = SUM(FORECAST_QTY * LIST_PRICE) from SILVER.FORECAST_MONTHLY joined to DIM_PRODUCT, inner-joined on PRODUCT_LINE and MONTH), train SNOWFLAKE.ML.FORECAST MEVO_HOL.GOLD.SALES_PLAN_MODEL on all but its last 3 months, forecast the last 3 months with INPUT_DATA => TABLE(<view of PRODUCT_LINE, MONTH, PLANNER_VALUE for those months>), SERIES_COLNAME => 'PRODUCT_LINE', TIMESTAMP_COLNAME => 'MONTH', and save it to MEVO_HOL.GOLD.SALES_PLAN_BACKTEST"
_FINAL = "train MEVO_HOL.GOLD.SALES_FORECAST_MODEL on all of MONTHLY_SALES_WITH_PLAN, forecast every planner month after the last month of actuals (Dec 2026 to Mar 2027) with a 90% interval, and save it as MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR (PRODUCT_LINE, FORECAST_MONTH, FORECAST_VALUE, LOWER_BOUND, UPPER_BOUND)"

CU_3 = f"Catch me up to the end of Lab 3 Step 3 (use ACCOUNTADMIN): {_SERIES}; then {_BACKTEST}. Show the forecast rows."
CU_4 = f"Catch me up to the end of Lab 3 Step 4: if MEVO_HOL.GOLD.SALES_BACKTEST doesn't exist, first {_SERIES} and {_BACKTEST}. Then show MAPE per product line for the ML backtest and for the planner forecast (SUM(FORECAST_QTY * LIST_PRICE) from SILVER.FORECAST_MONTHLY) against actuals for the 3 holdout months, side by side."
CU_5 = f"Catch me up to the end of Lab 3 Step 5: if MEVO_HOL.GOLD.MONTHLY_SALES_BY_LINE doesn't exist, first {_SERIES} and {_BACKTEST}. Then {_PLAN}. Show MAPE for ML only, ML + planner and planner only, per product line."
CU_6 = f"Catch me up to the end of Lab 3 Step 6: if MEVO_HOL.GOLD.MONTHLY_SALES_WITH_PLAN doesn't exist, first create it as described in Step 5. Then {_FINAL}. Show the Q1 2027 total by product line."
CU_7 = f"Catch me up to the end of Lab 3: make sure MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR exists (if not: {_FINAL}, building MONTHLY_SALES_WITH_PLAN first if needed). If semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV or agent MEVO_FILL_RATE_AGENT is missing, run Lab 1's Step 6 catch-up first. Then do Prompt L3.7."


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


WALK = {0: ("Opens a notebook, FILL_RATE_ANALYTICS, on this morning's MEVO_HOL data.", 'CoCo in Snowsight Workspaces creates it and the first cells, running as your role.', 'One shared, governed place instead of a spreadsheet on a laptop; anyone can rerun it.', None), 1: ('Charts 24 months of fill rate against the 94% target.', 'A SQL cell feeds its result straight into a Python chart cell. No export.', "SQL and Python side by side, and proof we're on the same numbers as this morning.", '~92% since August, below target every month.'), 2: ('Breaks short shipments down by reason, product line and supplier.', 'Grouped SQL plus two charts, including suppliers ranked by shorts.', 'Turns "we\'re short" into "here\'s who and what to fix".', 'Pune Precision Bearings drives about half the shorts, mostly Wheel Hub.'), 3: ('Builds monthly sales per line and trains a first forecast with Sep to Nov hidden.', 'One SQL call, SNOWFLAKE.ML.FORECAST: no Python libraries, no servers.', 'Hiding three months is a fair exam: we score it before anyone trusts it. Monthly beats weekly.', 'Weekly to monthly cut Control Arms error from ~49% to ~6%.'), 4: ("Scores ML and the planners' Excel on the same hidden quarter.", 'Compares each forecast with actual sales; average error per line (MAPE).', 'We measure "is ML better?" instead of debating it.', 'ML wins only on Control Arms; planners win the rest.'), 5: ("Retrains with the planners' forecast as an extra input.", "Adds a PLANNER_VALUE column; EXPLAIN_FEATURE_IMPORTANCE shows how much it's used.", "Not ML or people: the planners' judgement becomes an input you can measure.", 'TTX Brake Pads: ~11% error to ~2%.'), 6: ('Forecasts Jan to Mar 2027 per line, with a range, and saves it to Gold.', 'Retrains on all history and writes GOLD.SALES_FORECAST_NEXT_QTR.', 'A governed table everyone can use: Finance, Supply Chain, the agent, the dashboard.', '~$10.7M vs $11.9M last Q1; Wheel Hub ~30% down with the widest range.'), 7: ('Adds the forecast and stock-risk tables to the semantic view, then asks the agent about Q1.', 'CoCo updates the semantic view, re-grants the roles, and we test in the agent Preview.', "One assistant now answers what happened, why, and what's next.", 'Read the table the agent shows, not just its first sentence.'), 8: ('Adds a Forecast tab to the Monday dashboard from Lab 2.', 'CoCo adds the Q1 total, a chart with the range and a table; then Publish.', 'Leadership sees the plan next to fill rate, with the same roles, at the same link.', "One dashboard: where we are and where we're heading.")}


def walk(n):
    what, how, why, found = WALK[n]
    with st.container(border=True):
        st.markdown(":material/record_voice_over: **Walkthrough**  \n**What:** " + what + "  \n**How:** " + how + "  \n**Why:** " + why + (("  \n**Result:** " + found) if found else ""))


render_hero(
    "Hands-on Lab 3 · Afternoon",
    "Predict Next Quarter's Sales",
    "A notebook on the same governed data: find the root cause of the fill-rate slide, then forecast Q1 2027, <b>prove it against the planners' Excel</b>, and hand it to the assistant.",
    ["⏱ <b>2:00</b> to 3:00", "📓 SQL + Python notebook", "📈 SNOWFLAKE.ML.FORECAST", "🆚 ML vs planners", "🤝 ML + planners", "📊 Forecast tab on the dashboard"],
)

st.info("""**The story for the afternoon.** This morning you built governed Gold data and an assistant that explains the past. Finance's question is *how much will we sell next quarter?*, and today planners answer it in Excel.
In this lab you analyse fill rate in a notebook, train a forecast in one SQL call, **test it fairly against the planners' Excel forecast**, combine the two, and hand the result to this morning's agent.
Same database (MEVO_HOL), same tables, same semantic view.""")

render_credit_tips()
st.info(":material/bolt: **Keep it fast: run only the new cells.** Each prompt adds cells to the end of the same notebook. If CoCo says *Running the whole notebook*, stop it and say **run only the cells you just added**. Rerunning everything retrains the earlier models every time, which adds several minutes per step.")

with st.container(border=True):
    st.markdown("""**:material/checklist: What Gurvinder asked for, and where this lab covers it**

| Ask | Lab 3 step |
|---|---|
| Notebooks with Python and SQL | 0 to 2 (SQL and Python cells side by side) |
| Use cases by business area | 2 (Supply Chain: root cause by reason, line, supplier), 4 to 6 (Finance: next-quarter sales); more ideas in the Session 5 reference module |
| An ML model on sales data: next quarter's sales | 3 to 6 (train, test on a held-out quarter, beat or join the planners, forecast Q1 2027) |
| An agent on sales data | 7 (the morning's agent answers questions about the forecast) |
""")

with st.container(border=True):
    st.markdown("**:material/restart_alt: Lab 1 didn't finish, or this is a fresh account?** Run this first. It builds only what Lab 3 needs (data, Silver and the Gold fact table) and skips anything that already exists.")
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

Times are typical: the four model trainings took about 6 minutes of compute in total; the rest is CoCo writing cells and you reading the results. The *Look at the output* prompts are short and read-only.
""")

with st.container(border=True):
    st.markdown("""**:material/schedule: Where we should be**

2:09 trend chart · 2:17 root cause · 2:27 first forecast trained · 2:34 ML vs planner table · 2:43 combined model · 2:49 Q1 2027 saved · 2:55 agent answers about Q1 · 3:00 Forecast tab on the dashboard

Steps 3 to 5 are the heart of this lab. Behind after Step 2? Run the Step 2 **Catch me up** prompt and jump straight to Step 3.""")
with st.container(border=True):
    st.markdown("""**:material/insights: The results you'll build** (average forecast error on the hidden quarter, Sep to Nov 2026; lower is better)

| Model (holdout = Sep to Nov 2026) | Control Arms | TTX Brake Pads | Stabilizer Links | Wheel Hub |
|---|---|---|---|---|
| Weekly ML | 49% | 55% | 91% | 28% |
| Monthly ML | 5.7% | 14.9% | 81% | 23% |
| Planner Excel | 11.0% | 10.9% | 12.5% | 7.5% |
| ML + planner feature | 8.7% | **1.8%** | **7.3%** | 9.8% |

Your numbers will be close to these. **The takeaway:** ML doesn't replace your planners. It learns from their forecast and from history together, and you can **prove** when it helps.""")


# ---------------------------------------------------------------- Step 0
st.markdown("---")
render_step(0, "Create the notebook", 3)
walk(0)
based_on("ingest", "rag")
story(
    """Gurvinder asked for **notebooks with Python and SQL**: a place to explore, chart and model data without exporting it to a laptop.""",
    """- A **Snowflake Notebook** runs in the browser, next to the data. SQL and Python cells sit side by side.
- The result of a SQL cell flows straight into the next Python cell.
- It runs as **your role**, so this morning's access rules still apply. CoCo writes the cells; you can read and edit every line.""",
    """**Today:** analysis lives in Excel workbooks on someone's drive.
**After this step:** it lives in one shared notebook, on live data.
**So what:** anyone on the team can rerun it next month and **get the same answer**.""",
)
with st.container(border=True):
    st.markdown("""**1. Create the notebook.** In Snowsight go to **Projects, then Workspaces, then + Add new, then Notebook**. Name it `FILL_RATE_ANALYTICS`, and use role **ACCOUNTADMIN**.

**2. Connect it (first time only).** Click **Connect**. A **Connect your notebook** dialog opens: this creates a small personal compute service that runs your Python cells. Keep the defaults, and change one thing:

| Setting | Use |
|---|---|
| Service name | Keep the default (for example `ADMIN_SERVICE_1`) |
| Artifact repositories | Keep `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY` |
| Enable distributed compute | **Off** |
| Runtime | Keep the default (Python 3.12) |
| Service settings → Compute type | **CPU** (not GPU) |
| Service settings → Compute pool | Keep `SYSTEM_COMPUTE_POOL_CPU` |
| Service settings → **Idle timeout** | **Change 24 hours to 1 hour** (or the shortest option), so it stops costing credits soon after the lab |

Leave secrets, custom image and stage mounts empty. Click **Create and connect**. The first start takes **1 to 3 minutes**: read the next step while it starts.

**3. Set the warehouse.** SQL cells run on a warehouse: choose **MEVO_WH** in the notebook's warehouse selector.

**4. Open the Cortex Code panel** in the workspace. Each prompt below asks CoCo to write and run cells in this notebook.

:material/lightbulb: Read the code CoCo writes. The goal is for the team to leave knowing *how* SQL and Python work together here.""")
render_model_tip()
render_troubleshoot([
    ("Connect is stuck on *Starting* for more than 5 minutes", "Refresh the page and click **Connect** again; it reuses the same service. If it still fails, check the role is ACCOUNTADMIN."),
    ("You see a GPU option and wonder if you need it", "No. This lab is SQL plus light Python; CPU is enough and much cheaper."),
    ("No rows / *input_data is empty* later on", "Lab 1's row access policy is filtering rows for your role. Use ACCOUNTADMIN or MEVO_FINANCE, and build the series from SILVER tables as the prompts say."),
])

with st.container(border=True):
    st.markdown("""#### :material/school: What you just set up, in plain words

- **The notebook** is like a document where each block (a **cell**) is either **SQL** (to pull and total data) or **Python** (to chart it or do maths). It runs inside Snowflake, so the data never leaves.
- **Connect** started a small private computer for you that runs the Python cells. The **warehouse** (MEVO_WH) runs the SQL cells.
- **CoCo** writes the cells for you. Your job is to read what it wrote and check the output makes sense.""")

# ---------------------------------------------------------------- Step 1
st.markdown("---")
render_step(1, "Fill-rate trend (SQL + Python)", 6)
walk(1)
based_on("ingest")
story(
    """Before forecasting, look at the trend you're trying to explain. This step also shows the pattern the whole lab uses.""",
    """- **SQL** does the heavy lifting: it totals 4,400 order lines into 24 monthly rows inside Snowflake.
- **Python** takes those rows and draws the chart.
- A **text cell** holds the takeaway, so the notebook reads like a report.""",
    """**Today:** every new view of the data means rebuilding the chart.
**After this step:** the chart is live and easy to extend, for example by warehouse or customer.
**So what:** the team spends its time **on the answer, not on the spreadsheet**.""",
)
render_prompt("Prompt L3.1", "Set Up & Fill-Rate Trend", """In this notebook, using data in MEVO_HOL.GOLD:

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
st.caption(":material/lock_open: CoCo asks permission before it adds or runs cells. Click **Allow** (or **Allow in this chat**) each time; it only touches this notebook.")
render_expected("Four cells that all run. A chart of **24 months (Jan 2025 to Dec 2026)** with a dashed 94% line and **red markers on the 10 months below target**. The summary should say: a **spring dip every March to May** (88.5% in April 2026, the worst month), **strong months in between** (up to about 98%), and **four months in a row of decline from July (96%) to November (89.3%)**. December is month to date only.")
st.image(str(Path(__file__).parent.parent / "static" / "lab2_fill_rate_chart.png"), caption="What the notebook chart looks like: 24 months, 94% target line, red markers on months below target. Same data as Lab 1, Step 3.")
with st.container(border=True):
    st.markdown("""#### :material/school: How to read this

- **The SQL cell** added up about 4,400 order lines into **one row per month** (24 rows). That's the pattern for the whole lab: SQL does the heavy lifting inside Snowflake, so Python only gets a small, tidy result.
- **The Python cell** turned those 24 rows into the chart. The dashed green line is the **94% target**; each **red dot is a month below it**.
- **What it says:** Mevotech misses 94% every spring and has slid again since July. It's the same story as this morning's Lab 1, now in a notebook the team can rerun next month.""")


render_clue("The notebook shows the same story as this morning: the slide below 94% starts in August. Now dig into <b>which SKUs and suppliers</b> are behind it.", "~92%", "since Aug")

# ---------------------------------------------------------------- Step 2
st.markdown("---")
render_step(2, "Root cause by reason, line and supplier", 8)
walk(2)
based_on("ingest")
story(
    """Fill rate fell from August. Before predicting next quarter, Supply Chain needs to know **why**, because the same causes will drive the forecast.""",
    """- **By reason and product line:** which causes hit which lines.
- **By part:** the handful of parts behind 80% of the shortfall.
- **By supplier:** which suppliers sit behind those parts.""",
    """**Today:** Supply Chain pieces this together in Excel every month.
**After this step:** it's live and repeatable, and points at **which parts to expedite and which suppliers to call**.
**So what:** it confirms the morning's answer: one supplier, Pune Precision Bearings, is behind almost half the shorts.""",
)
render_prompt("Prompt L3.2", "Fill-Rate Root Cause", """Add a root-cause section using MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL
joined to MEVO_HOL.SILVER.DIM_PRODUCT. Since August 2026:

1. Stacked bar: short-shipped units and short value ($)
   by SHORT_SHIP_REASON and PRODUCT_LINE

2. Pareto chart: SKUs by short-shipped units (which SKUs make up 80%)

3. Short units by supplier (name and country)

4. MARKDOWN cell: "Top 3 root causes of the fill-rate decline"
   with the supporting numbers

Add these as NEW cells at the end and run only the new cells.
Don't rerun the earlier cells (that retrains earlier models and takes minutes).""")
render_expected("""Since August: **about 18,000 short-shipped units worth about $1.5M**. By units, **stockouts** are the biggest reason (about 42%), but by value **supplier delays** cost the most (about $720K), and **every supplier delay is a Wheel Hub Assembly** (the all-blue bar in the charts below).
The top 3 root causes in the summary cell:
- **Late wheel hubs from Pune Precision Bearings (India): almost half of all short units (about 46%) and two-thirds of short value (about $1M).** Pune is the only supplier with supplier delays.
- **Brake pads from Taichung Friction Materials (Taiwan):** about a quarter of short units, from stockouts, quality holds and allocation.
- **Stockouts on chassis and steering parts** from three Chinese suppliers, about a quarter of short units.

Pareto: about **20 SKUs make up 80% of the shorts**.""")
st.image(str(Path(__file__).parent.parent / "static" / "lab2_root_cause.png"), caption="Short-shipped units (left) and short value (right) by reason and product line. The supplier-delay bar is all Wheel Hub Assemblies.")
st.image(str(Path(__file__).parent.parent / "static" / "lab2_supplier_pareto.png"), caption="Short-shipped units by supplier since August: Pune Precision Bearings alone is about 46% of units and about $1M of short value, twice the next supplier.")
with st.container(border=True):
    st.markdown("""#### :material/school: How to read this

- **Left chart (units):** each bar is a *reason* for a short shipment, split by product line. Stockouts are the most common reason.
- **Right chart (dollars):** the same, but in money. **Supplier delay** is the most expensive reason, and the whole bar is one colour: **Wheel Hub Assemblies**.
- **Bottom chart (suppliers):** one supplier, **Pune Precision Bearings**, is about twice the next one.
- **What it says:** the problem isn't spread across 22,000 parts. It's **one product line and one supplier**. That's where Supply Chain and Procurement should look first.""")

look("Prompt L3.2b", "Drill into the top SKU", """Read-only. For the SKU with the most short-shipped units since August 2026, show:
- its product line, supplier and RISK_TIER from MEVO_HOL.GOLD.SKU_STOCK_RISK
- weekly ordered vs shipped units for the last 12 weeks
- any open purchase orders and their promised dates from SILVER.PURCHASE_ORDERS

Then one sentence: is supply arriving in time?""")

render_clue("<b>The root cause, quantified:</b> one supplier, <b>Pune Precision Bearings</b>, drives <b>almost half</b> (about 47%) of short-shipped units since August, mostly on Wheel Hub Assemblies. Fixing that line alone takes the network to <b>about 95%</b>.", "~½", "of shorts, one supplier")

# ---------------------------------------------------------------- Step 3
st.markdown("---")
render_step(3, "Monthly sales series and a fair holdout test", 10)
walk(3)
based_on("fcst_ad", "fcst_cls")
story(
    """Finance asks **how much will we sell next quarter?** Test a forecast the way you'd test a planner: **hide the last quarter, forecast it, and compare with what actually happened.**""",
    """- **The data:** monthly ordered value per product line. Ordered, not shipped, because we want real demand.
- **The fair test:** the model never sees September to November 2026.
- **The model:** one SQL statement, `SNOWFLAKE.ML.FORECAST`, builds a forecast per product line with a likely range.""",
    """**Today:** forecasts are built by hand, and nobody can say how accurate they are.
**After this step:** a BI analyst builds one in SQL in minutes, and it can be measured.
**So what:** you can show Finance **how accurate it is** before anyone relies on it.""",
)
render_whats_happening("Training takes about 30 to 90 seconds. One model is trained per product line (multi-series), with automatic seasonality.")
render_prompt("Prompt L3.3", "Build the Series, Hold Out a Quarter and Train", f"""Add a forecasting section. Use exactly the syntax below (don't look it up).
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

Add these as NEW cells at the end and run only the new cells.
Don't rerun the earlier cells (that retrains earlier models and takes minutes).""")
st.caption(":material/info: CoCo may show its plan first and ask **Proceed, modify, or cancel?** Answer **proceed**. Training takes about 1 to 3 minutes. If CoCo offers to also print the holdout error (MAPE), say yes: it's the number Step 4 uses.")
render_expected("""**Four things are created in MEVO_HOL.GOLD:**
- `MONTHLY_SALES_BY_LINE`: **23 months** (Jan 2025 to Nov 2026) of ordered sales per product line. The partial December is left out so it doesn't look like a sudden drop.
- `MONTHLY_SALES_TRAIN`: the same, but **stopping at August 2026**. September to November is hidden from the model: that's the **holdout quarter**.
- `SALES_BACKTEST_MODEL`: the trained forecast model.
- `SALES_BACKTEST`: its forecast for the hidden quarter, **21 rows** (7 product lines x 3 months), each with a forecast, a low and a high.

**And two charts** like the ones below: blue is what really happened, orange is the forecast, the shaded band is the likely range, and the grey area is the hidden quarter.""")
st.image(str(Path(__file__).parent.parent / "static" / "lab2_backtest.png"), caption="Backtest: Control Arms (left) is close; Wheel Hub Assemblies (right) overshoots in November. The grey area is the quarter the model never saw.")
with st.container(border=True):
    st.markdown("""#### :material/school: How to read this (no ML background needed)

**What we just did.** We pretended it was the end of August, asked the model to forecast September to November, then compared that with what actually happened. That's a **backtest**: the fairest way to judge a forecast before anyone relies on it.

**The shaded band (the "90% interval").** The model's likely range. It's saying: *"I'm 90% sure the real number lands in here."* A good model has most actual points inside the band, and a narrow band means it's confident.

**The error number (MAPE).** The average miss, as a percentage. **5.7%** means the forecast was off by about 6 cents in the dollar, on average. Under about 10% is good for monthly sales.

**What our result says:**

| Product line | Average miss | What happened |
|---|---|---|
| **Control Arms** | **about 6%** | All 3 months inside the band, and November almost exactly right. A steady line, so the model does well. |
| **Wheel Hub Assemblies** | **about 23%** | September and October inside the band, but **November overshoots by about $600K**. Look at the chart: last November had a huge spike (about $2.35M), so the model expected the same seasonal jump again. It didn't come. |

**The so-what, in one line:** the model is already good on steady lines, but it **only knows history**. It can't know that a spike last year was a one-off, or that Pune's supply problems are holding Wheel Hub back. Your planners do. That's exactly what the next two steps test: **Step 4** compares the model with the planners' own Excel forecast, and **Step 5** gives the model the planners' numbers as an extra input.""")
with st.container(border=True):
    st.markdown("""**:material/record_voice_over: The takeaway, in plain words**

*We hid the last quarter and asked the model to forecast it. Control Arms: within about 6%, every month inside the band. Wheel Hub: fine for two months, then it overshot November, because last November had a big spike. The model only knows history. Who would have known last year's spike wasn't coming back? The planners. So next we test the model against them, then combine the two.*

**Common question: what does the model actually do?** It learns the patterns in the history, the overall trend and the repeating seasonal shape like the spring dip, and projects them forward. The method is called *gradient boosting*, but you don't need to tune anything: one SQL statement does it.""")

look("Prompt L3.3b", "What did the model produce?", """Read-only.
1. Show MONTHLY_SALES_BY_LINE: months per product line, first and last month
2. Show the 21 rows of GOLD.SALES_BACKTEST (series, month, forecast, lower, upper)
3. SHOW SNOWFLAKE.ML.FORECAST IN SCHEMA MEVO_HOL.GOLD

Explain in 3 bullets what the lower and upper bounds mean for a planner.""")
render_explanation("Why monthly, not weekly?", """**Pick the grain that matches the decision.** A week of Mevotech orders holds only a handful of large distributor orders per product line, so weekly totals jump around and are mostly noise: a weekly model on this data misses by roughly **30% to 90%**. Add those weeks up into **months** and the noise averages out: the error on Control Arms drops to about **6%**. Choosing the right grain is often the biggest accuracy win, and it costs nothing.

It also matches how Finance plans: the question is *how much will we sell next quarter*, not next Tuesday.

**How the model works:** SNOWFLAKE.ML.FORECAST finds the trend and the seasonal pattern (like the spring dip) automatically, and builds **one forecast per product line**. It needs at least 12 points per line; we have 23 months. (Quickstart: *ML Forecasting & Anomaly Detection*, multi-series section.)""")
render_troubleshoot([
    ("Timestamp type error", "Ask: *Cast MONTH to TIMESTAMP_NTZ and retrain.*"),
    ("Unknown function or syntax with SYSTEM$REFERENCE", "The older quickstarts use SYSTEM$REFERENCE. The current syntax is INPUT_DATA => TABLE(view_name)."),
    ("A cell fails on a missing package", "Ask CoCo to use only pandas and matplotlib, which ship with notebooks."),
])
render_catch_up(CU_3)

# ---------------------------------------------------------------- Step 4
st.markdown("---")
render_step(4, "Evaluate: ML vs the planners' Excel forecast", 7)
walk(4)
based_on("fcst_cls")
story(
    """Accuracy only means something next to **today's process**. The planners already forecast in Excel, so score both on the same hidden quarter.""",
    """- **Error %** (MAPE) is the average miss: 10% means off by a tenth, on average.
- Compare three numbers per line for September to November: the ML forecast, the planners' forecast, and what really happened.""",
    """**Today:** the forecast is accepted or ignored, with no score.
**After this step:** an honest scorecard, line by line.
**So what:** you can say **where ML beats the spreadsheet and where the planners know better**. That's how trust is built.""",
)
render_prompt("Prompt L3.4", "Score ML Against the Planner Forecast", """Add an evaluation section:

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

Only add and run the NEW cells. Don't rerun the earlier cells:
that would retrain the model and cost another few minutes.""")
st.caption(":material/timer: Takes about 2 to 3 minutes.")
render_expected("""A bar chart and a table with one row per product line. **ML wins only Control Arms** (about 6% error vs the planners' 11%). **The planners win the other 6 lines**, often by a lot: for example Wheel Hub 23% (ML) vs 8% (planners), and Stabilizer Links 81% vs 12%.""")
st.image(str(Path(__file__).parent.parent / "static" / "lab2_ml_vs_planner.png"), caption="Average error on the hidden quarter, per product line: blue is ML, orange is the planners. Shorter bars are better.")
with st.container(border=True):
    st.markdown("""#### :material/school: How to read this (no ML background needed)

**What we just did.** Two forecasts for the same hidden quarter (September to November): the ML model from Step 3, and the planners' own Excel forecast. Then we scored both against what really happened.

**The bars.** Each bar is an **average miss**: 10% means the forecast was off by about 10 cents in the dollar. **Shorter is better.** Blue is ML, orange is the planners.

**What the result says:**

| | |
|---|---|
| **ML wins 1 line: Control Arms** | Control Arms is Mevotech's steadiest line, so learning from history works well (about 6% error). |
| **Planners win 6 lines** | The other lines jump around more, and the model has only about 20 months of history, less than two full years, so it can't yet tell a seasonal pattern from a one-off. It overshoots some lines and undershoots others. |
| **The planners' misses are steady** | They're about 10 to 18% **high** on most lines, every month. A steady miss is easy to correct, and planners know things the history can't show: promotions, customer programmes, new parts. |

**Other columns you may see:** `CV_MAPE` is the model's own self-test on its training data, and it warned us: high numbers there meant it would struggle on those lines. `BIAS` says whether a forecast runs high (positive) or low (negative).

**The so-what:** this is an **honest** result, and that's good. It tells Finance exactly where ML is ready (steady lines) and where people still know better. Instead of choosing one, **Step 5 combines them**: the model gets the planners' forecast as an extra input.""")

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
walk(5)
based_on("fcst_ad")
story(
    """The planners know things the history doesn't, like supplier issues and customer commitments. The model sees patterns they miss. So **use both**.""",
    """- Add the planners' Excel forecast as an extra input to the model.
- The model learns, for each product line, how much to trust the planners.
- It can show how much the planner number mattered.""",
    """**Today:** it's ML *or* the planners.
**After this step:** ML **with** the planners, more accurate than either on several lines (for example, TTX Brake Pads goes from about 11% error with the planners alone to about 2%).
**So what:** the planners keep their judgement, and the numbers get better.""",
)
render_prompt("Prompt L3.5", "Train with the Planner Forecast as a Feature", """Add a section "ML + planner":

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

Add these as NEW cells at the end and run only the new cells.
Don't rerun the earlier cells (that retrains earlier models and takes minutes).""")
st.caption(":material/timer: Takes about 3 to 4 minutes (one new model is trained).")
render_expected("""A table with three error columns per product line (**ML only**, **ML + planner**, **planner only**) and a feature-importance list where **PLANNER_VALUE is the top feature**. Typical results:

| Product line | ML only | ML + planner | Planner only |
|---|---|---|---|
| TTX Brake Pads | 15% | **2%** | 11% |
| Stabilizer Links | 81% | **7%** | 12% |
| Wheel Hub Assemblies | 23% | 10% | **8%** |
| Control Arms | **6%** | 9% | 11% |
| Ball Joints, Inner and Outer Tie Rods | 26 to 40% | about the same | **11 to 17%** |""")
st.image(str(Path(__file__).parent.parent / "static" / "lab2_feature_importance.png"), caption="EXPLAIN_FEATURE_IMPORTANCE(): one row per product line. SCORE is how much the model leaned on the planners' number: high for Stabilizer Links (1.17), TTX Brake Pads (0.38) and Wheel Hub (0.24), the lines that improved most; close to 0 for the rest.")
with st.container(border=True):
    st.markdown("""#### :material/school: How to read this (no ML background needed)

**What we just did.** We trained a second model that sees **two things**: the sales history *and* the planners' Excel forecast for each month (`PLANNER_VALUE`). The model learns, line by line, **how much to trust the planners**.

**The three columns.** The same average-miss score as Step 4 (lower is better), for three approaches on the same hidden quarter.

**What the result says:**

| | |
|---|---|
| **Big wins** | **TTX Brake Pads** drops from 15% to **2%**, and **Stabilizer Links** from 81% to **7%**. On both, ML + planner now beats the planners on their own. **Wheel Hub** more than halves (23% to 10%). |
| **No real change** | Ball Joints and the Tie Rods barely move, and the planners still win there. |
| **One step back** | **Control Arms** gets slightly worse (6% to 9%). ML alone was already best on that steady line. |

**Feature importance** says how much each input mattered. `PLANNER_VALUE` comes out on top, and it's highest exactly on the lines that improved most: the model leaned on the planners where they knew more than the history.

**The so-what:** there's no single winner, and that's the point. **Pick the best approach per line**: ML alone on steady lines like Control Arms, ML + planner where it wins (TTX, Stabilizer Links), and the planners' own number elsewhere. The planners keep their judgement, and the forecast gets better. (This is one three-month test, so treat small differences as directional.)""")
look("Prompt L3.5b", "Pick the best model per line", """Read-only. From the three-way MAPE comparison, make a table:
PRODUCT_LINE | best approach | its MAPE | how much better than the planners (points).
Then recommend in 3 bullets which approach Mevotech should use for each line, and why.""")
render_explanation("What you just did", """This is the pattern for demand planning at Mevotech: **keep the planners' knowledge, add the model's memory**. Next steps the team could try, using the same pattern:
- More features: open PO quantity, supplier lead time, promotions, price changes.
- Per-SKU forecasts for the top 50 SKUs (SERIES_COLNAME on SKU).
- Retrain weekly with a task (see the stretch goals).""")
render_catch_up(CU_5)

render_clue("<b>ML plus the planners beats either alone</b> on several lines: TTX Brake Pads goes from about 11% error to about 2%. A forecast good enough to size the Wheel Hub safety stock for Q1.", "~2%", "error, ML + planners")

# ---------------------------------------------------------------- Step 6
st.markdown("---")
render_step(6, "Forecast Q1 2027 and save it to Gold", 6)
walk(6)
based_on("fcst_ad")
story(
    """The hidden quarter was only for testing. Now train on **all** the history and forecast the real next quarter.""",
    """- Retrain on every month, plus the planners' numbers for December 2026 to March 2027.
- Save the result to Gold as **SALES_FORECAST_NEXT_QTR**: a forecast and a likely range for each line and month.
- The agent and the dashboard can use it straight away.""",
    """**Today:** the quarterly forecast is a one-off spreadsheet.
**After this step:** Finance has a **Q1 2027 forecast by product line, with a range**, refreshable any time.
**So what:** a wide range on Wheel Hub tells Supply Chain to **hold more safety stock** there.""",
)
render_prompt("Prompt L3.6", "Final Model and Q1 2027 Forecast", """Add a final section:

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

Add these as NEW cells at the end and run only the new cells.
Don't rerun the earlier cells (that retrains earlier models and takes minutes).""")
st.caption(":material/timer: Takes about 3 minutes (the final model is trained on all the history).")
render_expected("""**SALES_FORECAST_NEXT_QTR** with **28 rows** (7 product lines x 4 months, December 2026 to March 2027), each with a forecast, a low and a high. Then a **Q1 2027 vs Q1 2026** table and bar chart. Typical results:

| Product line | Q1 2026 actual | Q1 2027 forecast (likely range) | vs last year |
|---|---|---|---|
| Control Arms | $3.7M | **$3.8M** ($3.6M to $4.1M) | about +5% |
| Wheel Hub Assemblies | $4.1M | **$2.8M** ($2.2M to $3.5M) | about **-30%** |
| TTX Brake Pads | $1.2M | **$1.3M** ($1.2M to $1.4M) | about +5% |
| Ball Joints | $1.3M | **$1.2M** ($0.8M to $1.6M) | about -7% |
| Inner Tie Rods, Outer Tie Rods, Stabilizer Links | $0.4M to $0.7M each | slightly lower | -3% to -12% |
| **Total** | **$11.9M** | **about $10.7M** | about -10% |

**Sanity check:** every line except Wheel Hub should land **within about 12% of last year**. If most lines come out far lower than last year, check the planners' future months in SILVER.FORECAST_MONTHLY: the model follows them closely.""")
st.image(str(Path(__file__).parent.parent / "static" / "lab2_q1_forecast.png"), caption="Q1 2027 forecast (orange, with its likely range) next to Q1 2026 actuals (blue). Wheel Hub is the one line forecast well below last year, and it has the widest range.")

with st.container(border=True):
    st.markdown("""#### :material/school: How to read this (no ML background needed)

**What we just did.** We stopped testing and did it for real: trained the final model on **all** 23 months, gave it the planners' numbers for the coming months, and saved its forecast as a Gold table the agent and dashboard can use.

**Forecast, low and high.** For each line and month, the model's best guess plus a **likely range** (the same 90% band as before). A **wide** range means *less certain*: plan with more safety stock. A **narrow** range means you can plan tighter.

**Why is Wheel Hub forecast 30% down?** Look back at Step 3's chart: Wheel Hub had a big spike last winter (November 2025 to January 2026), which made Q1 2026 unusually high. This autumn that spike didn't come back, so the model expects a lower Q1. It's also the **least certain** line (the widest range, $2.2M to $3.5M). For Supply Chain, that means **plan stock nearer the top of the range** for Wheel Hub, the same line that's already short.

**Read it critically.** A forecast is only as good as its inputs. This model leans on the planners' numbers, so if those are stale or half-filled, the forecast follows them. Always compare with last year before anyone uses it. That's the check in *You should see* above, and the reason the forecast belongs in governed data everyone can see and question.

**The so-what:** Finance now has a **Q1 2027 sales forecast by product line, with a range**, sitting next to the fill-rate data, and it can be refreshed any time with one rerun.""")
look("Prompt L3.6b", "Read the forecast table", """Read-only. Show MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR for January to March 2027 as a pivot:
product lines as rows, months as columns, forecast values in $K.
Add a column for the range (upper minus lower) as a % of the forecast, and flag any line over 50%.""")
render_catch_up(CU_6)

render_clue("<b>Q1 2027 is forecast</b> by product line with a range. A wide range on Wheel Hub means carrying more safety stock there, which is exactly the line we need to fix.", "", "", "📈")

# ---------------------------------------------------------------- Step 7
st.markdown("---")
render_step(7, "Close the loop: ask the agent about the forecast", 6)
walk(7)
based_on("agents", "supply")
story(
    """The forecast is only useful if people can ask about it where they already work: **CoWork and this morning's agent**.""",
    """- Add the forecast table to the **same semantic view**, with a *forecast sales* metric and words like *next quarter*.
- Also add the **stock-risk** table, so it can say which parts are at risk.
- The agent already uses that view, so it answers these questions **with no changes**.
- This morning's access rules still apply.""",
    """**Today:** *what's next quarter, and are we ready?* needs three reports and a meeting.
**After this step:** one assistant answers **what happened, why, and what's next**.
**So what:** try *Control Arms is our biggest line next quarter. Is its fill rate on target, and are any parts at risk?*""",
)
render_prompt("Prompt L3.7", "Add the Forecast and Stock Risk to the Semantic View", """Update semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV.
CREATE OR REPLACE it with EVERYTHING it already has (tables, relationships, facts,
dimensions, metrics, synonyms, instructions, verified queries), plus:

1. THE FORECAST: table MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR (no relationship needed)
   - dimensions PRODUCT_LINE, FORECAST_MONTH; facts FORECAST_VALUE, LOWER_BOUND, UPPER_BOUND
   - metric FORECAST_SALES = SUM(FORECAST_VALUE), synonyms "forecast", "next quarter"
   - instruction: "next quarter" means January to March 2027

2. STOCK RISK: table MEVO_HOL.GOLD.SKU_STOCK_RISK, related to DIM_PRODUCT on SKU
   - dimensions RISK_TIER, NEXT_PROMISED_DATE; facts AVAILABLE_QTY, WEEKS_OF_COVER, OPEN_PO_QTY
   - synonyms "stock risk", "at risk" for RISK_TIER

3. GRANTS (CREATE OR REPLACE removes the old ones):
   - GRANT SELECT on the semantic view, SALES_FORECAST_NEXT_QTR and SKU_STOCK_RISK
     to MEVO_FINANCE and MEVO_SUPPLY_CHAIN

Then DESCRIBE it and run one test query of FORECAST_SALES by PRODUCT_LINE.
Don't call the agent: I'll test it in the Snowsight UI.""")
render_expected("DESCRIBE shows the two new tables and the FORECAST_SALES metric, the grants are back, and the test query returns 7 product lines with Control Arms the biggest (about $3.8M for January to March).")

st.markdown("""**Now ask the agent, in the Snowsight UI** (no CoCo credits). Open **AI & ML, then Agents, then MEVO_FILL_RATE_AGENT, then Preview**, click **New thread**, and paste each question. The agent picks up the new tables automatically, because it already uses this semantic view.""")
for q in [
    "What is the sales forecast for next quarter by product line, and which line has the widest range of uncertainty?",
    "Control Arms is our biggest line next quarter. What's its fill rate this month, and are any Control Arms SKUs at stock risk?",
]:
    st.code(q, language="text", wrap_lines=True)
render_expected("""**Question 1:** a table of the January to March 2027 forecast by product line, often with a range chart. **Control Arms is the biggest** (about $3.8M), and **Wheel Hub Assemblies has the widest range** (about $2.2M to $3.5M, a spread of about $1.2M).
**Question 2:** Control Arms fill rate this month is about **93.6%**, just under 94%, with a few SKUs short (for example MVT-CA-1001 on allocation and MVT-CA-1015 on quality hold), plus their **risk tier** and when supply is due. It may also quote a supplier note from Search, for example a Ningbo port-congestion delay.""")
with st.container(border=True):
    st.markdown("""#### :material/school: How to read this (no AI background needed)

**What we just did.** We gave the morning's semantic view two new tables: the **forecast** from Step 6 and the **stock-risk** table from Lab 1. The agent reads that view, so it can now answer questions about **next quarter** and **which parts are at risk**, without anyone changing the agent.

**Click Show inspector** (or the tool steps) to see how it answered. Question 2 typically uses **Analyst** several times (fill rate, short SKUs, risk tier) and **Search** for the supplier note: one question, several tools, one answer.

**Read the headline critically.** The agent writes its summary sentence from the results, and it can occasionally get it wrong, for example calling Wheel Hub "the biggest" when the table it just showed says Control Arms. The **numbers in the table** come straight from the semantic view, so trust those, and tell people to check the table, not just the first sentence. This is the same lesson as Step 6: check before you rely on it.

**Why the grants step matters.** Replacing a semantic view removes the access you'd granted on it. Without step 3, Finance and Supply Chain would suddenly get *no access* in CoWork. Granting again straight after any replace is a good habit.

**The so-what:** one assistant now covers **what happened** (fill rate), **why** (documents), and **what's next** (the forecast and the parts at risk). A question that used to need three reports and a meeting.""")
render_catch_up(CU_7)

# ---------------------------------------------------------------- Step 8
st.markdown("---")
render_step(8, "Add a Forecast tab to the morning's dashboard", 5)
walk(8)
st.caption(":material/menu_book: Docs: [Snowflake Dashboards](https://docs.snowflake.com/en/user-guide/snowflake-dashboards)")
story(
    """Leadership's Monday review should show **next quarter**, not just last month. Add it to the dashboard from Lab 2 instead of building a new report.""",
    """- In Snowsight, ask CoCo to add a **Forecast** tab to the existing dashboard. Filters carry across tabs.
- The tiles use the same forecast metric as the agent.
- **Publish**, and everyone you shared it with sees the new tab.""",
    """**Today:** fill rate, penalties and forecasts sit in separate reports.
**After this step:** all three are in **one place leadership opens every week**.
**So what:** one link, the same definitions, and anyone can ask a follow-up in CoWork.""",
)
render_prompt("Prompt L3.8", "Add a Forecast Tab to This Morning's Dashboard", """/dashboard Open the "Mevotech Fill Rate" dashboard from Lab 2 and add a tab "Forecast":

- BAR CHART: Q1 2027 FORECAST_SALES by PRODUCT_LINE, with LOWER_BOUND and UPPER_BOUND
  as error bars, from MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV
- SCORECARD: total forecast sales for January to March 2027
- TABLE: FORECAST_MONTH x PRODUCT_LINE with the forecast and the bounds

Keep the existing Overview tab unchanged, and save the file. Don't try to publish:
I'll click Publish changes myself.""")
st.caption(":material/timer: Takes about 2 to 3 minutes. CoCo edits the dashboard file; **publishing is one click you do yourself** (next).")
render_expected("""A new **Forecast** tab next to Overview with three tiles:
- **Q1 2027 Forecast Sales:** about **$11M** (January to March 2027).
- **Q1 2027 Forecast Sales by Product Line:** bars from highest to lowest (**Control Arms** first, then **Wheel Hub**), each with a line showing its likely range. Wheel Hub has the **tallest range line**.
- **Forecast by Month and Product Line:** a table with **21 rows** (3 months x 7 lines) and the low and high for each.""")
c1, c2 = st.columns(2)
with c1:
    st.image(str(Path(__file__).parent.parent / "static" / "lab2_forecast_tab.png"), caption="The Forecast tab: total Q1 2027 forecast and the forecast by product line, with range lines. Note Publish changes at the top.")
with c2:
    st.image(str(Path(__file__).parent.parent / "static" / "lab2_forecast_tab_2.png"), caption="The table tile: forecast, lower and upper bound for each month and product line.")
st.markdown("""**Publish it (1 click).** At the top of the dashboard, click **Publish changes**. Everyone you shared it with in Lab 2 now sees the Forecast tab at **the same CoWork link**, with no new link to send.

Then open that link in **CoWork** and ask: *Which line has the widest forecast range, and is it also below its fill-rate target?*""")
with st.container(border=True):
    st.markdown("""#### :material/school: How to read this

- **The total ($11M)** is the whole business for next quarter, about 10% below last year's Q1. Most of that gap is Wheel Hub (see Step 6).
- **Each bar** is one product line's forecast; the **thin line on top** is its likely range. A **tall range line means less certain**: Wheel Hub's runs from about $2.2M to $3.5M, so Supply Chain should plan stock toward the top of it.
- **The table** is the same forecast month by month, for anyone who needs the detail.
- **Filters:** the Product line and Region filters work on the order data, so they don't change the forecast tiles. That's expected.

**The so-what:** leadership's Monday dashboard now shows **last month and next quarter side by side**, from the same governed data the agent uses. No new report, no new link.""")

render_clue("<b>The loop is closed:</b> the same agent now answers <i>what happened, why, and what's next</i>, and the dashboard has a Forecast tab. Mevotech can watch the Wheel Hub fix land month by month.", "", "", "🔁")


# ---------------------------------------------------------------- Finale
st.markdown("---")
st.html("""<div class="mv-hero" style="padding:24px 30px"><div class="mv-kicker">What the afternoon found</div>
<h1 style="font-size:1.9rem">Can Mevotech plan next quarter with confidence?</h1>
<p>Yes, <b>if it combines the model with the planners</b>. On its own, ML only beat the planners' Excel on one steady line. Given the planners' forecast as an input, it beat both on the lines that swing most, and it produced a tested <b>Q1 2027 forecast with a range</b> that Finance, Supply Chain and the agent can all use.</p>
<div class="mv-chips"><span class="mv-chip">Q1 2027 <b>~$10.7M</b></span><span class="mv-chip">vs Q1 2026 <b>$11.9M</b></span><span class="mv-chip">Best error <b>~2%</b> (TTX)</span></div></div>""")

render_findings([
    {"big": "~$10.7M", "label": "Q1 2027 sales forecast, all product lines", "color": "#2B75BB",
     "what": "About 10% below Q1 2026. Six of seven lines land within about 12% of last year; <b>Wheel Hub</b> is the exception, forecast about 30% down after last winter's spike.",
     "action": "Use it as the Q1 baseline in the Monday review, next to the fill-rate tiles.", "who": "Finance"},
    {"big": "~2%", "label": "forecast error on TTX Brake Pads, ML + planners", "color": "#24282B",
     "what": "Down from 11% with the planners alone and 15% with ML alone. Stabilizer Links improved the same way (12% to 7%).",
     "action": "Feed the planners' Excel into the model every month instead of choosing one or the other.", "who": "Demand Planning"},
    {"big": "1 of 7", "label": "lines where ML alone beat the planners", "color": "#1B5A94",
     "what": "<b>Control Arms</b>, the steadiest line (about 6% error). Elsewhere the planners knew things the history couldn't show.",
     "action": "Pick the best approach per line: ML on steady lines, ML + planners where it wins, planners elsewhere.", "who": "BI + Demand Planning"},
    {"big": "$2.2M–$3.5M", "label": "Wheel Hub Q1 2027 range, the widest of any line", "color": "#F2A900",
     "what": "The least certain forecast is on the line that's already short, from the supplier that's already late.",
     "action": "Plan Wheel Hub stock toward the top of the range, and track it against the Pune delivery dates.", "who": "Supply Chain"},
    {"big": "30% → 6%", "label": "error from weekly to monthly forecasting", "color": "#C0392B",
     "what": "Weekly totals were mostly noise from a handful of large orders. Forecasting monthly, the way Finance plans, removed most of the error, for free.",
     "action": "Forecast at the grain of the decision: monthly for the quarter plan.", "who": "BI team"},
])

st.markdown("#### :material/compare_arrows: Before and after")
render_before_after([
    ("Next quarter planned from an Excel workbook nobody had ever scored",
     "<b>Every forecast scored on a hidden quarter</b>, so Finance knows how far to trust each line"),
    ("ML <i>or</i> the planners, a debate with no data behind it",
     "<b>ML with the planners</b>: their judgement as an input, and accuracy you can measure (TTX 11% to 2%)"),
    ("One number per line, with no idea how certain it is",
     "<b>A forecast and a likely range</b>, so Supply Chain can size safety stock where it's least certain (Wheel Hub)"),
    ("Analysis on someone's laptop, rebuilt every month",
     "<b>One governed notebook</b> anyone can rerun, on the same data and roles as the rest of the day"),
    ("Forecast in one file, fill rate in another, and a meeting to join them",
     "<b>One agent and one dashboard</b> answer what happened, why, and what's next, at the same CoWork link"),
])

st.html("""<div class="mv-clue" style="border-left-color:#2B75BB;background:linear-gradient(90deg,#EAF2FA 0%,#FFFFFF 100%);border-color:#BCD6EE">
<div class="mv-ic">🎯</div><div><div class="mv-k" style="color:#1B5A94">The one-line story for Gurvinder</div>
<div class="mv-t" style="font-size:1.08rem"><i>“We didn't replace the planners, we made them measurable. Mevotech now has a tested Q1 2027 forecast of about $10.7M, with a range on every line, built in SQL by the BI team in an afternoon, and the line we need to fix, Wheel Hub, is also the one we're least sure about.”</i></div></div></div>""")
st.caption("Numbers from the lab data (holdout September to November 2026; forecast January to March 2027). Your figures will be close, but may differ slightly.")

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

render_check("""Check Lab 3, change nothing: confirm in MEVO_HOL.GOLD the views MONTHLY_SALES_BY_LINE and MONTHLY_SALES_WITH_PLAN, the models SALES_BACKTEST_MODEL, SALES_PLAN_MODEL and SALES_FORECAST_MODEL (SHOW SNOWFLAKE.ML.FORECAST IN SCHEMA MEVO_HOL.GOLD), and table SALES_FORECAST_NEXT_QTR with its row count. Also confirm MEVO_FILL_RATE_SV includes SALES_FORECAST_NEXT_QTR. PASS or FAIL for each.""")

st.success(""":material/arrow_forward: **At 3:00 PM:** we take what you built today to the business: CoWork, Cortex Sense and Snowflake Dashboards on the same governed data, including this forecast.""")
