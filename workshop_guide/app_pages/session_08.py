import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_presenter

render_session_header(8, "Dashboards & Apps", "2:55 PM", "30 min", "A Fill Rate dashboard shared into CoWork, a Streamlit command center, and a look at Snowflake App Runtime")

render_technologies_used([
    {"name": "Snowflake Dashboards (Preview)", "description": "AI-first dashboards built with CoCo in Workspaces. Shared as an artifact that opens in CoWork, where viewers ask follow-up questions on any tile. Tile queries run with the viewer's own privileges.", "icon": "dashboard"},
    {"name": "Streamlit in Snowflake (GA)", "description": "Python data apps that run inside Snowflake, next to the data, with the viewer's governance applied.", "icon": "web"},
    {"name": "Snowflake App Runtime (GA)", "description": "Full web apps (Next.js or Python) built and deployed by CoCo to a live URL inside Snowflake, with SSO and RBAC inherited. Not available on trial accounts, so it's a demo today.", "icon": "rocket_launch"},
])

st.info("""
:material/swap_horiz: **Power BI stays Mevotech's reporting standard.** This session shows the three ways to put the same Gold layer and agent
in front of people inside Snowflake: a **dashboard** for a quick governed view, a **Streamlit app** for an operational tool, and a **full web app** when you need custom UI.
""")

render_split(
    you=["Paste 2 prompts in Snowsight Workspaces", "Share the dashboard and open it in CoWork", "Watch the App Runtime demo"],
    coco=["Builds a 3-tab fill-rate dashboard with filters", "Writes a Streamlit command center", "Scaffolds and deploys a web app (demo)"],
)
render_new_chat()

render_step(1, "Build a fill-rate dashboard", 12)
render_whats_happening("In Workspaces, `/dashboard` loads CoCo's dashboard skill. You describe the dashboard; CoCo writes the tiles, SQL and layout into a `.dash` file you can keep editing.")

with st.container(border=True):
    st.markdown("Open **Projects, then Workspaces** in Snowsight and paste the prompt below into the CoCo panel there. (Or choose **Create, then Dashboard**.)")

PROMPT_8_1 = """/dashboard Build a dashboard called "Mevotech Fill Rate" on the semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV (use the Gold tables directly if a tile needs it). Treat the latest ORDER_DATE in the data as "today".

Tabs:
1. Overview: scorecards for fill rate MTD vs the 94% target, total sales MTD, short-shipped units MTD and total penalty exposure MTD; a monthly fill-rate line for the last 18 months with a reference line at 94%; short-shipped units by product line for the last 3 months.
2. Customers: contracted customers below their contract target this month with fill rate, target and penalty exposure, sorted by exposure.
3. Stock risk: HIGH and MEDIUM risk SKUs from MEVO_HOL.GOLD.SKU_STOCK_RISK with supplier, weeks of cover and next promised date.

Add dashboard filters for REGION and PRODUCT_LINE, and a chart action so clicking a product line on the Overview filters the other tiles."""

render_prompt("Prompt 8.1", "Build the Fill Rate Dashboard", PROMPT_8_1)
render_expected("A `.dash` file with 3 tabs. The fill-rate scorecard shows about 91% against 94%, and clicking a product line filters the other tiles.")

with st.container(border=True):
    st.markdown("""
**Share it and open it in CoWork:**
1. In Workspaces, choose **Create artifact** on the dashboard, then **Share** it with role `MEVO_FINANCE`.
2. Open the shared link. It opens in **CoWork**.
3. Ask a follow-up on a tile, for example: *Why is fill rate below target for Wheel Hub Assemblies this month?*
""")
render_troubleshoot([
    ("`/dashboard` isn't recognized", "You're in CoCo Desktop. Dashboards are built in **Snowsight Workspaces**; open CoCo there."),
    ("A tile errors on the semantic view", "Ask: *Rewrite that tile's SQL against MEVO_HOL.GOLD tables instead.*"),
    ("Chart action not added", "Chart actions need tiles that query the same table or view. Ask CoCo which tiles qualify."),
])

render_step(2, "Build a Streamlit command center", 12)
render_whats_happening("Same Gold layer, but as an app with a chat page wired to your agent. Built-in Streamlit charts only, so it runs on a trial account without extra network access.")

PROMPT_8_2 = """In Workspaces, create a Streamlit app called FILL_RATE_COMMAND_CENTER in MEVO_HOL.ANALYTICS. If a compute pool is needed, create MEVO_APP_POOL (CPU_X64_S, min and max 1 node).

Page 1 - Command Center: st.metric cards for fill rate MTD vs 94% (red if below), sales MTD and penalty exposure MTD; st.line_chart of monthly fill rate from GOLD.FACT_ORDER_LINE_FILL; st.dataframe of contracted customers below target from GOLD.CUSTOMER_MONTHLY_FILL. Use the latest ORDER_DATE as "today".

Page 2 - Ask the Assistant: a chat that calls MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT, with 3 example questions as buttons.

Use st.connection("snowflake"). Use only built-in Streamlit charts (no plotly or other pip packages). Generate the code and run the preview."""

render_prompt("Prompt 8.2", "Build the Streamlit Command Center", PROMPT_8_2)
render_expected("A running preview with KPI cards (fill rate in red) and a chat page that answers through the agent. The compute pool can take 2 to 5 minutes to start.")
render_troubleshoot([
    ("*No module named plotly*", "Ask: *Replace plotly with st.line_chart and st.bar_chart.*"),
    ("Compute pool stuck starting", "Wait up to 5 minutes, and carry on with Step 3 while it starts."),
    ("Chat page errors on the agent call", "Ask CoCo to call the agent with SNOWFLAKE.CORTEX.DATA_AGENT_RUN and show the error."),
])

render_step(3, "Snowflake App Runtime (facilitator demo)", 6)
st.error(":material/do_not_touch: **Watch the facilitator's screen.** App Runtime isn't available on trial accounts, so Carson runs this from a Snowflake demo account.")
with st.container(border=True):
    st.markdown("""
In **CoCo Desktop**, the `snowflake-apps` skill scaffolds a Next.js app, wires it to Snowflake data, runs it locally and deploys it to a live URL:
```text
$snowflake-apps Build a Mevotech fill-rate web app: a page listing contracted customers below target with penalty exposure,
a drill-down per customer showing monthly fill rate and top short-shipped SKUs, and a button to ask MEVO_FILL_RATE_AGENT why.
Query MEVO_HOL.GOLD as the signed-in user. Deploy it when it works.
```
**What to notice:** one URL that stays the same across redeploys, Snowflake SSO for sign-in, and queries that run as the viewer so the Session 7 policies still apply.
""")

render_explanation("Dashboard, Streamlit or App Runtime: which one when?", """
| Use | Best for | Built with |
|-----|----------|-----------|
| **Snowflake Dashboards** | A governed KPI view people open in CoWork and question in plain English | `/dashboard` in Workspaces |
| **Streamlit in Snowflake** | Analyst tools, data exploration, operational apps in Python | CoCo in Workspaces or Desktop |
| **App Runtime** | Custom UI, multi-step workflows, rich interactions (Next.js or Python) | `$snowflake-apps` in CoCo Desktop or CLI |

All three run inside Snowflake's security perimeter and inherit RBAC. Power BI keeps reading the same Gold layer.
""")

render_check("""Check Session 8, change nothing: list the dashboard artifacts I can see, and confirm the Streamlit app FILL_RATE_COMMAND_CENTER exists in MEVO_HOL.ANALYTICS. PASS or FAIL for each.""")

render_presenter("""
**Timing:** budget 30 min. Start the Streamlit prompt (Step 2) right after sharing the dashboard; the compute pool start overlaps the App Runtime demo.

**The line to land:** "One Gold layer and one agent, three ways to put them in front of people, and the same governance every time."

**Prep:** have the App Runtime app pre-built and deployed in the demo account in case the live build runs long.
""")

render_key_concepts([
    {"term": "Dashboard artifact", "definition": "A read-only, shareable copy of a .dash file. Shared links open in CoWork; later changes are published to the same artifact."},
    {"term": "Caller's rights", "definition": "Dashboard tiles, Streamlit queries and App Runtime queries can all run as the viewer, so masking and row access apply automatically."},
    {"term": "Application service", "definition": "The App Runtime object behind a deployed web app: one stable URL, immutable versions, roll back by pointing at an older version."},
])

render_what_you_built([
    "Mevotech Fill Rate dashboard with 3 tabs, filters and a chart action, shared into CoWork",
    "FILL_RATE_COMMAND_CENTER Streamlit app with a chat page on the agent",
    "Seen a full web app deployed with Snowflake App Runtime",
])
