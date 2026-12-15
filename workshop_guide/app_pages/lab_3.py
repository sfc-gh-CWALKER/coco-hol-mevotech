import streamlit as st
from components import render_hero, render_prompt, render_explanation, render_expected, render_troubleshoot, render_step, render_whats_happening

DOCS_DASH = "https://docs.snowflake.com/en/user-guide/snowflake-dashboards"
DOCS_APP = "https://docs.snowflake.com/en/developer-guide/snowflake-app-runtime/about-snowflake-app-runtime"
QS_DASH = ("Getting Started with Snowflake Dashboards", "https://www.snowflake.com/en/developers/guides/getting-started-with-snowflake-dashboards/")
QS_APP = ("Building AI Apps with CoCo", "https://www.snowflake.com/en/developers/guides/accelerate-app-dev-coco/")

render_hero(
    "Hands-on Lab 3 · Before lunch + optional",
    "Dashboards and Apps",
    "Turn the morning's semantic view into a <b>Monday-morning fill-rate dashboard</b> shared in CoWork, and see where custom apps fit.",
    ["⏱ <b>11:45</b> to 12:00 (Part A)", "📊 Snowflake Dashboards", "💬 Follow-ups in CoWork", "🧩 App Runtime demo", "🐍 Streamlit fallback"],
)
st.info("""Labs 1 and 2 gave Finance and Supply Chain an assistant they can talk to. Some people still want a **dashboard** they open every Monday, and some processes need a **custom app**.
Both are built here by CoCo on the **same governed Gold tables and semantic view**, with the **same roles and policies**: no extracts, no separate BI licence.""")

st.markdown("""
| Part | What | Time | Runs on a trial account? |
|---|---|---|---|
| A | Fill-rate dashboard with CoCo, shared into CoWork (**everyone, before lunch**) | 15 min | **Yes** (Snowflake Dashboards, preview) |
| B | A fill-rate web app on Snowflake App Runtime | 15 min | **No.** App Runtime needs a paid account. Watch the facilitator, or try it later in Mevotech's account |
| B (fallback) | The same idea as a Streamlit in Snowflake app | 10 min | **Yes** |
""")

# ---------------------------------------------------------------- Part A
st.markdown("---")
render_step(1, "Part A: Build a fill-rate dashboard with CoCo", 15)
st.caption(f":material/menu_book: Docs: [Snowflake Dashboards]({DOCS_DASH}) · Quickstart: [{QS_DASH[0]}]({QS_DASH[1]})")
with st.container(border=True):
    st.markdown("""**:material/help: Why this step**

CoWork answers the questions people think to ask. Leadership still wants a **Monday-morning view** that's the same every week: fill rate vs target, who's below contract, where the shorts come from. Today that's an Excel or Power BI report someone rebuilds by hand.

**:material/build: How it works**

- **Snowflake Dashboards** are built by describing them to CoCo with the `/dashboard` skill in Snowsight Workspaces. CoCo writes each tile's SQL against your **semantic view**, picks the chart, and lays it out on a grid.
- Every tile runs live with the **viewer's own privileges**, so Lab 1's masking and row access apply: Supply Chain sees Canada and no margin.
- You **share** the dashboard as an artifact. It opens in **CoWork**, where viewers can click a chart to filter the others and **ask follow-up questions on any tile**.

**:material/factory: What this means for Mevotech**

The weekly fill-rate review comes straight from the same definitions as CoWork and the agent: no extracts, no copy-paste, no separate BI licence for the people who only view it. When someone asks *why did November drop?*, they ask the dashboard itself.""")

with st.container(border=True):
    st.markdown("""In Snowsight go to **Projects, then Workspaces**, open **Cortex Code**, and paste the prompt below.
(You can also choose **+ Add new, then Dashboard** and build it by hand.)""")

render_prompt("Prompt L3.1", "Build the Fill-Rate Dashboard", """/dashboard Build (or rebuild, overwriting the existing file) a "Mevotech Fill Rate" dashboard.
- Data: semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV, warehouse MEVO_WH
- "Today" = the latest ORDER_DATE in the data

Tab "Overview":
1. Scorecards: fill rate month to date vs the 94% target, total sales MTD, total penalty exposure this month, and number of contracted customers below target.
2. A line chart of monthly fill rate for 2025 to 2026 with a reference line at 94%.
3. A bar chart of short-shipped units by SHORT_SHIP_REASON and PRODUCT_LINE for the last 4 months.
4. A table of the 10 customers furthest below their target this month, with fill rate, target and penalty exposure.

Add dashboard filters for PRODUCT_LINE and REGION, and a chart action so clicking a product line on the short-ship chart filters the other tiles.""")
render_expected("A .dash file opens in your workspace with scorecards (fill rate below 94%), the monthly trend with the target line, the short-ship chart, and the customer table, plus filters for product line and region.")
render_prompt("Prompt L3.1b", "Look at the output: check the tiles", """Read-only. For each tile on the Mevotech Fill Rate dashboard, show me the SQL it runs
and confirm it uses MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV.
Then tell me which tile would answer "why did fill rate drop in November?".""")
st.caption(":material/schedule: The **Forecast** tab is added this afternoon at the end of Lab 2, once the forecast exists.")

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

st.success(""":material/restaurant: **That's the morning. Stop here for lunch.** After Michelle's session (1:00), **Lab 2** forecasts next quarter's sales and adds a Forecast tab to this dashboard. Parts B and C below are optional: fast finishers can try Part C now, and the facilitator demos Part B (App Runtime) at 3:00.""")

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

st.success(""":material/flag: **That's the full stack on one governed copy of the data:** pipeline, semantic view, agent and CoWork (Lab 1, morning) → dashboard (Lab 3 Part A, before lunch) → forecast, plugged into the agent and a Forecast tab on the dashboard (Lab 2, afternoon).""")
