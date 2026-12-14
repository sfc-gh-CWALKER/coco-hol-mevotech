import streamlit as st
from components import render_prompt, render_explanation, render_expected, render_troubleshoot, render_step, render_whats_happening

DOCS_DASH = "https://docs.snowflake.com/en/user-guide/snowflake-dashboards"
DOCS_APP = "https://docs.snowflake.com/en/developer-guide/snowflake-app-runtime/about-snowflake-app-runtime"
QS_DASH = ("Getting Started with Snowflake Dashboards", "https://www.snowflake.com/en/developers/guides/getting-started-with-snowflake-dashboards/")
QS_APP = ("Building AI Apps with CoCo", "https://www.snowflake.com/en/developers/guides/accelerate-app-dev-coco/")

st.title("Lab 3 (optional): Dashboards and Apps")
c1, c2 = st.columns(2)
c1.markdown(":material/schedule: **Optional, for fast finishers or after the day** (about 30 min)")
c2.markdown(":material/construction: **Building:** a Snowflake Dashboard shared into CoWork, then (demo) a full web app on Snowflake App Runtime")

st.info("""Labs 1 and 2 gave Finance and Supply Chain an assistant they can talk to. Some people still want a **dashboard** they open every Monday, and some processes need a **custom app**.
Both are built here by CoCo on the **same governed Gold tables and semantic view**, with the **same roles and policies**: no extracts, no separate BI licence.""")

st.markdown("""
| Part | What | Time | Runs on a trial account? |
|---|---|---|---|
| A | Fill-rate dashboard with CoCo, shared into CoWork | 15 min | **Yes** (Snowflake Dashboards, preview) |
| B | A fill-rate web app on Snowflake App Runtime | 15 min | **No.** App Runtime needs a paid account. Watch the facilitator, or try it later in Mevotech's account |
| B (fallback) | The same idea as a Streamlit in Snowflake app | 10 min | **Yes** |
""")

# ---------------------------------------------------------------- Part A
st.markdown("---")
render_step(1, "Part A: Build a fill-rate dashboard with CoCo", 15)
st.caption(f":material/menu_book: Docs: [Snowflake Dashboards]({DOCS_DASH}) · Quickstart: [{QS_DASH[0]}]({QS_DASH[1]})")
st.markdown(":material/help: **Why:** dashboards are built by describing them to CoCo. Every tile is live SQL with the **viewer's own privileges**, so the masking and row access from Lab 1 apply. Shared into CoWork, viewers can **ask follow-up questions on any tile**.")

with st.container(border=True):
    st.markdown("""In Snowsight go to **Projects, then Workspaces**, open **Cortex Code**, and paste the prompt below.
(You can also choose **+ Add new, then Dashboard** and build it by hand.)""")

render_prompt("Prompt L3.1", "Build the Fill-Rate Dashboard", """/dashboard Build (or rebuild, overwriting the existing file) a "Mevotech Fill Rate" dashboard using the semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV (warehouse MEVO_WH). "Today" is the latest ORDER_DATE in the data.

Tab "Overview":
1. Scorecards: fill rate month to date vs the 94% target, total sales MTD, total penalty exposure this month, and number of contracted customers below target.
2. A line chart of monthly fill rate for 2025 to 2026 with a reference line at 94%.
3. A bar chart of short-shipped units by SHORT_SHIP_REASON and PRODUCT_LINE for the last 4 months.
4. A table of the 10 customers furthest below their target this month, with fill rate, target and penalty exposure.

Tab "Forecast" (only if MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR exists): a bar chart of Q1 2027 forecast sales by product line with the lower and upper bounds.

Add dashboard filters for PRODUCT_LINE and REGION, and a chart action so clicking a product line on the short-ship chart filters the other tiles.""")
render_expected("A .dash file opens in your workspace with two tabs, scorecards showing fill rate below 94%, and filters for product line and region.")

with st.container(border=True):
    st.markdown("""**Share it into CoWork**
1. In the dashboard, choose **Create artifact** (or **Share**), and share it with roles **MEVO_FINANCE** and **MEVO_SUPPLY_CHAIN**.
2. Open the link. It opens in **CoWork**. Ask a follow-up on a tile, for example: *"Why did fill rate drop in November?"*
3. Switch role to **MEVO_SUPPLY_CHAIN** and open the same dashboard. You see Canada only, and margin tiles are blank, because tiles run with **caller's rights**.""")
render_troubleshoot([
    ("No /dashboard skill or no Dashboard option", "Snowflake Dashboards is in preview. Make sure you're in Snowsight Workspaces with CoCo open, and refresh."),
    ("Tiles return no rows as Supply Chain", "Expected for US-only customers. Supply Chain's row access policy limits it to Canada."),
])
render_explanation("Dashboards vs CoWork vs Power BI", """
- **CoWork:** ask anything, get an answer and a chart. Best for questions you didn't plan for.
- **Snowflake Dashboards:** curated tiles the BI team owns, with conversational follow-ups in CoWork. Best for the Monday fill-rate review.
- **Power BI:** stays for enterprise reporting and can read the same semantic view. The definitions live in Snowflake either way.
""")

# ---------------------------------------------------------------- Part B
st.markdown("---")
render_step(2, "Part B: A fill-rate web app on Snowflake App Runtime (demo)", 15)
st.caption(f":material/menu_book: Docs: [Snowflake App Runtime]({DOCS_APP}) · Quickstart: [{QS_APP[0]}]({QS_APP[1]})")
st.error(""":material/do_not_touch: **App Runtime isn't available on trial accounts.** Watch the facilitator run this from a Snowflake demo account, or run it later in Mevotech's own (paid) account. The prompt below is what you'd use.""")
st.markdown(":material/help: **Why:** when a workflow needs a custom UI (an expedite-approval screen, multi-step forms, rich interactions), CoCo builds a full **Next.js** web app and deploys it inside Snowflake to one URL, with **Snowflake SSO and RBAC inherited**. No servers, no credentials to manage.")

render_prompt("Prompt L3.2", "Build and Deploy the Expedite App (paid account)", """/snowflake-apps Build a Next.js app called "Mevotech Expedite Desk" on Snowflake App Runtime:

1. Page 1, "At-risk SKUs": a table from MEVO_HOL.GOLD.SKU_STOCK_RISK of HIGH and MEDIUM risk SKUs (SKU, product line, weeks of cover, open PO qty, next promised date, supplier), sortable, with a risk-tier filter.
2. Page 2, "Customer impact": for a selected SKU, the contracted customers who ordered it in the last 8 weeks, with their fill rate vs target from MEVO_HOL.GOLD.CUSTOMER_MONTHLY_FILL.
3. Page 3, "Ask": a chat box that sends the question to the Cortex Agent MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT and shows the answer.
4. Run queries as the signed-in user so Lab 1's row access and masking policies apply.

Run it locally first, then deploy it and give me the URL. Then share it with role MEVO_SUPPLY_CHAIN.""")
render_whats_happening("CoCo scaffolds the project, writes an app.yml, runs `snow app deploy`, and returns a URL that stays the same across redeploys. Every deploy is a new immutable version, so rolling back is one command.")

with st.expander(":material/swap_horiz: Fallback on a trial account: build it as a Streamlit in Snowflake app instead", expanded=False):
    st.markdown("Streamlit in Snowflake runs on trial accounts. It's the Python-first, guardrailed option for data apps, while App Runtime is for full custom web apps.")
    render_prompt("Prompt L3.3", "Fill-Rate Command Center (Streamlit, trial-friendly)", """Create (CREATE OR REPLACE) a Streamlit in Snowflake app called FILL_RATE_COMMAND_CENTER in MEVO_HOL.ANALYTICS using warehouse MEVO_WH. Use only built-in Streamlit charts (no extra packages).

1. Page "Overview": fill rate MTD vs 94% as a metric, monthly fill rate line chart, and short units by reason as a bar chart, from MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL.
2. Page "At-risk SKUs": HIGH and MEDIUM SKUs from MEVO_HOL.GOLD.SKU_STOCK_RISK with a product-line filter.
3. Page "Forecast": Q1 2027 forecast by product line from MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR (skip the page if the table doesn't exist).

Deploy it and give me the URL.""")
    render_expected("A three-page app in Snowsight, under Projects, then Streamlit.")

st.success(""":material/flag: **That's the full stack on one governed copy of the data:** pipeline (Lab 1) → semantic view and agent (Lab 1) → CoWork (Lab 1) → forecast (Lab 2) → dashboard and app (Lab 3).""")
