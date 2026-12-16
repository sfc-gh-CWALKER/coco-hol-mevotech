from pathlib import Path
import streamlit as st
from components import render_hero, render_sub, render_story, render_findings, render_before_after, render_clue, render_prompt, render_explanation, render_expected, render_troubleshoot, render_step, render_whats_happening, render_model_tip

DOCS_DASH = "https://docs.snowflake.com/en/user-guide/snowflake-dashboards"
DOCS_APP = "https://docs.snowflake.com/en/developer-guide/snowflake-app-runtime/about-snowflake-app-runtime"
QS_DASH = ("Getting Started with Snowflake Dashboards", "https://www.snowflake.com/en/developers/guides/getting-started-with-snowflake-dashboards/")
QS_APP = ("Building AI Apps with CoCo", "https://www.snowflake.com/en/developers/guides/accelerate-app-dev-coco/")

render_hero(
    "Hands-on Lab 2 · Before lunch",
    "The Fill-Rate Dashboard, and the Answer",
    "Turn the morning's work into a <b>Monday-morning fill-rate dashboard</b> shared through CoWork, and land the answer to the day's question: <b>what does it take to get back above 94%?</b>",
    ["⏱ <b>11:45</b> to 12:00", "📊 Snowflake Dashboards", "🔗 Shared via CoWork link", "🎯 The 94% answer"],
)
st.info("""Lab 1 gave Finance and Supply Chain an assistant they can talk to. Leadership still wants a **dashboard** they open every Monday. CoCo builds it here on the **same governed semantic view**, with the **same roles and policies**: no extracts, no separate BI licence. Then we put the morning's findings together into **the answer**.""")

# ---------------------------------------------------------------- Part A
st.markdown("---")
render_step(1, "Build the fill-rate dashboard with CoCo in Snowsight", 15)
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

def shot(name, caption):
    p = Path(__file__).parent.parent / "static" / name
    if p.exists():
        st.image(str(p), caption=caption)


st.caption(":material/savings: Save credits: start a **new CoCo chat** for the dashboard, pick **Auto (Efficient)** in the model picker with low thinking effort, and use warehouse **MEVO_WH**.")
render_sub("A1", "Open CoCo in Snowsight Workspaces")
st.markdown("""This part uses **CoCo in the Snowsight UI**, not CoCo Desktop. Dashboards are built and published in Workspaces.

1. In Snowsight, go to **Projects**, then **Workspaces**, then **My Workspace**.
2. Open the **CoCo** panel on the right (the ✦ button), and click **+** for a new chat.
3. Check the top bar shows role **ACCOUNTADMIN** and a warehouse (MEVO_WH or COMPUTE_WH).
4. In the model picker under the chat box, change **Auto (Balanced)** to **Auto (Efficient)**.""")
render_model_tip()

render_sub("A2", "Ask CoCo to build the dashboard")
render_prompt("Prompt L2.1", "Build the Fill-Rate Dashboard", """/dashboard Build (or rebuild, overwriting the existing file) a "Mevotech Fill Rate" dashboard.
- Data: semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV, warehouse MEVO_WH
- "Today" = the latest ORDER_DATE in the data

Tab "Overview":
1. SCORECARDS: fill rate month to date vs the 94% target, total sales MTD,
   total penalty exposure this month, number of contracted customers below target
2. LINE CHART: monthly fill rate for 2025 to 2026 with a reference line at 94%
3. BAR CHART: short-shipped units by SHORT_SHIP_REASON and PRODUCT_LINE, last 4 months
4. TABLE: the 10 customers furthest below their target this month,
   with fill rate, target and penalty exposure

Add dashboard filters for PRODUCT_LINE and REGION, and a chart action so clicking a
product line on the short-ship chart filters the other tiles.""")
st.markdown("""**Follow CoCo's lead (3 to 5 min):**
- CoCo usually starts in **plan mode**: it lists the tiles and SQL it intends to build. Read the plan and reply **yes** (or ask for changes).
- CoCo writes `mevotech_fill_rate.dash` and opens it. Each new tile has **Undo / Keep** buttons; the panel shows *1 file changed*.
- Click **Run** (top left) to load the data, then **Keep all** in the CoCo panel to accept every tile.
- If CoCo asks a question (for example which date column to use), answer it, and say *ORDER_DATE*.""")
shot("dash_coco_panel.png", "CoCo in Workspaces builds the dashboard from the prompt: review the tiles, then Keep all")
render_expected("Four scorecards (**fill rate MTD 93.6%** in red against 94%, sales MTD, penalty exposure, 5 contracted customers below target), the monthly fill-rate trend with a red 94% line (the spring 2026 dip and the slide from August), the short-ship chart by reason and product line (**Wheel Hub Assemblies** on top), and the customers-below-target table (**Keystone Fleet Parts** first), plus Product Line and Region filters.")
shot("dash_built.png", "The finished Mevotech Fill Rate dashboard")
render_prompt("Prompt L2.1b", "Look at the output: interrogate the dashboard", """Read-only. For the Mevotech Fill Rate dashboard:
1. Show me the SQL behind each tile and confirm it uses MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV
2. Which tile answers "why did fill rate drop in November?", and what does it show?
3. If we fixed only Wheel Hub Assemblies stockouts and supplier delays since August 2026,
   what would network fill rate have been? Add that as a scorecard called
   "Fill rate if Wheel Hub was fixed".""")
st.caption(":material/schedule: The **Forecast** tab is added this afternoon at the end of Lab 3, once the forecast exists.")

render_sub("A3", "Publish it as an artifact and share it through CoWork")
c1, c2 = st.columns([1.1, 1])
with c1:
    st.markdown("""1. In the dashboard's top bar, click **Publish artifact**.
2. Under **Who has access**, search for and add the roles **MEVO_FINANCE** and **MEVO_SUPPLY_CHAIN**.
3. Note the message: **Viewers run with their own privileges**. Each viewer's tiles run with **their** role (caller's rights), so Lab 1's masking and row access apply.
4. Click **Publish**, then **Copy link** (the 🔗 icon next to Publish artifact).
5. Paste the link in a new tab. **It opens in CoWork** as a live dashboard.
6. In CoWork, use the chat bar on the dashboard and ask a follow-up on a tile:
   *"Why did fill rate drop in November, and what would it take to get back above 94%?"*""")
with c2:
    shot("dash_publish.png", "Publish artifact: add roles, then Publish and Copy link")
st.success(""":material/share: **The CoWork link is the deliverable.** Paste it into Teams or email for the Monday fill-rate review. Finance opens it and sees everything. Supply Chain opens **the same link** and sees Canada only, with no margin, and nobody built a second report. To update it later, edit the `.dash` file and publish again: the link stays the same.""")
render_troubleshoot([
    ("No /dashboard skill or no Dashboard option", "Snowflake Dashboards is in preview. Make sure you're in Snowsight Workspaces with CoCo open, and refresh."),
    ("Tiles show *Run* or no data", "Click **Run** at the top of the dashboard. Check a warehouse is selected in the top bar."),
    ("Publish artifact is greyed out", "Accept the tiles first (**Keep all**) so the file is saved."),
    ("Supply Chain sees fewer rows or blank margin", "Expected: tiles run with the viewer's role. That's the governance working."),
])
render_explanation("Dashboards vs CoWork vs Power BI", """
- **CoWork:** ask anything, get an answer and a chart. Best for questions you didn't plan for.
- **Snowflake Dashboards:** curated tiles the BI team owns, with conversational follow-ups in CoWork. Best for the Monday fill-rate review.
- **Power BI:** stays for enterprise reporting and can read the same semantic view. The definitions live in Snowflake either way.
""")

# ---------------------------------------------------------------- The so-what
st.markdown("---")
st.html("""<div class="mv-hero" style="padding:24px 30px"><div class="mv-kicker">The answer to the day's question</div>
<h1 style="font-size:1.9rem">What does it take to get back above 94%?</h1>
<p>Not a fix across 22,000 parts. <b>One product line, one supplier, a handful of SKUs and the customers with penalty clauses.</b> Before today Mevotech could see the fill rate; now it can see <b>what to fix, what each fix is worth, and who needs to act</b>.</p>
<div class="mv-chips"><span class="mv-chip">Today <b>~92%</b></span><span class="mv-chip">Target <b>94%</b></span><span class="mv-chip">Fix Wheel Hub → <b>~95%</b></span></div></div>""")

render_findings([
    {"big": "~95%", "label": "fill rate if Wheel Hub shortages were fixed (from about 92%) · found in Lab 1, Step 6", "color": "#2B75BB",
     "what": "Stockouts and supplier delays on <b>Wheel Hub Assemblies</b>, one of 7 product lines, explain the whole miss.",
     "action": "Put the expedite budget and safety stock on Wheel Hub first, not spread across every line.", "who": "Supply Chain"},
    {"big": "~½", "label": "of all short-shipped units since August (about 47%) · found in Lab 1, Step 5", "color": "#24282B",
     "what": "One supplier, <b>Pune Precision Bearings</b>, drives almost half the shorts. Its delay reports explain why.",
     "action": "A supplier review backed by the delay reports, and a dual-source decision for hub assemblies.", "who": "Procurement"},
    {"big": "~$1M", "label": "lost sales recoverable since August · found in Lab 1, Step 6", "color": "#1B5A94",
     "what": "Revenue Mevotech ordered but couldn't ship, on that one line alone.",
     "action": "Track recovered sales weekly on the dashboard as the fix lands.", "who": "Finance"},
    {"big": "$152K", "label": "contract penalty exposure, Aug to Nov · found in Lab 1, Step 6", "color": "#F2A900",
     "what": "<b>9 contracted customers</b> below their targets, <b>Keystone Fleet Parts</b> first, at 82 to 86% for four months.",
     "action": "Allocate scarce stock to the accounts with penalty clauses first, as the contracts allow.", "who": "Sales + Supply Chain"},
    {"big": "1 in 2", "label": "HIGH-risk SKUs with no PO arriving before they run out · found in Lab 1, Steps 3 and 6", "color": "#C0392B",
     "what": "The next stockouts are already visible: half of today's HIGH-risk SKUs have no supply arriving in time.",
     "action": "Expedite those purchase orders this week, before they hit next month's fill rate.", "who": "Supply Chain"},
])

st.markdown("#### :material/compare_arrows: Before and after")
render_before_after([
    ("Fill rate pieced together from ERP and Salesforce exports in Excel, days after month-end",
     "<b>One governed fill-rate number</b>, defined once, the same in CoWork, the dashboard and Power BI"),
    ("The <i>why</i> buried in contracts, case notes and supplier emails",
     "<b>The why on demand:</b> the agent combines the numbers with the contract clause and the supplier report"),
    ("“We're below 94%” with no clear next step",
     "<b>The fix, ranked:</b> Wheel Hub and one supplier get Mevotech back to <b>about 95%</b>, worth about $1M"),
    ("Penalty exposure discovered when the credit note arrives",
     "<b>$152K of exposure visible now</b>, by customer, before the quarter closes"),
    ("Finance, Supply Chain and Power BI each with their own number",
     "<b>Each role sees only what it should</b>, from the same agent and the same CoWork link"),
    ("Next quarter planned from an untested spreadsheet",
     "<b>A tested Q1 2027 forecast</b> that combines ML with the planners' knowledge (Lab 3)"),
])

st.html("""<div class="mv-clue" style="border-left-color:#2B75BB;background:linear-gradient(90deg,#EAF2FA 0%,#FFFFFF 100%);border-color:#BCD6EE">
<div class="mv-ic">🎯</div><div><div class="mv-k" style="color:#1B5A94">The one-line story for Gurvinder</div>
<div class="mv-t" style="font-size:1.08rem"><i>“Mevotech doesn't have a fill-rate problem across 22,000 parts. It has a <b>Wheel Hub and one-supplier problem</b> worth about <b>$1M in lost sales and $152K in penalties</b>. Now the business can see it, ask about it and act on it themselves, every morning, without waiting for BI.”</i></div></div></div>""")
st.caption("Numbers from the lab data (orders from August 1 to December 11, 2026). Every one comes from the semantic view, so anyone can reproduce it in CoWork: ask *What would our fill rate be since August if Wheel Hub stockouts and supplier delays were fixed?*")

st.success(""":material/restaurant: **That's the morning. Stop here for lunch.** After Michelle's session (1:00), **Lab 3** checks whether the fix holds next quarter: a tested Q1 2027 forecast, plugged into the agent and a Forecast tab on this dashboard.""")

# ---------------------------------------------------------------- Part B
st.markdown("---")
st.markdown("### :material/extension: Optional extras (fast finishers or after the day)")
with st.expander(":material/web: Optional: a custom web app on Snowflake App Runtime (needs a paid account, not a trial)"):
    st.caption(f":material/menu_book: Docs: [Snowflake App Runtime]({DOCS_APP}) · Quickstart: [{QS_APP[0]}]({QS_APP[1]})")
    st.error(""":material/do_not_touch: **App Runtime isn't available on trial accounts.** Watch the facilitator run this from a Snowflake demo account, or run it later in Mevotech's own (paid) account. The prompt below is what you'd use.""")
    st.markdown(":material/help: **Why:** when a workflow needs a custom UI (an expedite-approval screen, multi-step forms, rich interactions), CoCo builds a full **Next.js** web app and deploys it inside Snowflake to one URL, with **Snowflake SSO and RBAC inherited**. No servers, no credentials to manage.")

    render_prompt("Prompt L2.2", "Build and Deploy the Expedite App (paid account)", """/snowflake-apps Build a Next.js app called "Mevotech Expedite Desk" on Snowflake App Runtime:

    1. Page 1, "At-risk SKUs": a table from MEVO_HOL.GOLD.SKU_STOCK_RISK of HIGH and MEDIUM risk SKUs (SKU, product line, weeks of cover, open PO qty, next promised date, supplier), sortable, with a risk-tier filter.
    2. Page 2, "Customer impact": for a selected SKU, the contracted customers who ordered it in the last 8 weeks, with their fill rate vs target from MEVO_HOL.GOLD.CUSTOMER_MONTHLY_FILL.
    3. Page 3, "Ask": a chat box that sends the question to the Cortex Agent MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT and shows the answer.
    4. Run queries as the signed-in user so Lab 1's row access and masking policies apply.

    Run it locally first, then deploy it and give me the URL. Then share it with role MEVO_SUPPLY_CHAIN.""")
    render_whats_happening("CoCo scaffolds the project, writes an app.yml, runs `snow app deploy`, and returns a URL that stays the same across redeploys. Every deploy is a new immutable version, so rolling back is one command.")

with st.expander(":material/dashboard_customize: Optional: a Streamlit in Snowflake app (works on the trial)"):
    st.markdown("Streamlit in Snowflake runs on trial accounts. It's the Python-first, guardrailed option for data apps, while App Runtime is for full custom web apps.")
    render_prompt("Prompt L2.3", "Fill-Rate Command Center (Streamlit, trial-friendly)", """Create (CREATE OR REPLACE) a Streamlit in Snowflake app called FILL_RATE_COMMAND_CENTER in MEVO_HOL.ANALYTICS using warehouse MEVO_WH. Use only built-in Streamlit charts (no extra packages).

    1. Page "Overview": fill rate MTD vs 94% as a metric, monthly fill rate line chart, and short units by reason as a bar chart, from MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL.
    2. Page "At-risk SKUs": HIGH and MEDIUM SKUs from MEVO_HOL.GOLD.SKU_STOCK_RISK with a product-line filter.
    3. Page "Forecast": Q1 2027 forecast by product line from MEVO_HOL.GOLD.SALES_FORECAST_NEXT_QTR (skip the page if the table doesn't exist).

    Deploy it and give me the URL.""")
    render_expected("A three-page app in Snowsight, under Projects, then Streamlit.")

st.success(""":material/flag: **The full stack on one governed copy of the data:** pipeline, semantic view, agent and CoWork (Lab 1) → dashboard and the 94% answer (Lab 2) → a tested forecast, plugged into the agent and the dashboard (Lab 3).""")
