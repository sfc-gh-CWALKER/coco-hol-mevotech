import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_expected, render_troubleshoot, render_presenter

render_session_header(9, "Streamlit Fill Rate Command Center (Optional)", "Anytime", "30 min", "A 2-page Streamlit in Snowflake app: fill-rate KPIs plus a chat with MEVO_FILL_RATE_AGENT")

st.warning("""
:material/info: **This session is optional.** Power BI remains Mevotech's reporting tool. This is for fast finishers who want to see
how quickly an operational app can sit on the same Gold layer and agent. The core platform is complete after Sessions 1 to 8.
""")

render_technologies_used([
    {"name": "Streamlit in Snowflake (SiS)", "description": "Python data apps that run inside Snowflake using only built-in packages. No external network access is needed.", "icon": "web"},
    {"name": "Workspaces", "description": "An IDE in Snowsight where Cortex Code creates, previews and deploys Streamlit apps.", "icon": "code"},
    {"name": "st.connection(\"snowflake\")", "description": "Inherits the logged-in user's session, so masking and row access policies still apply.", "icon": "terminal"},
])

render_split(
    you=["Open Workspaces in Snowsight", "Paste 1 prompt into CoCo there", "Click Run, then Deploy"],
    coco=["Creates a compute pool", "Writes a 2-page Streamlit app", "Wires the chat page to your agent"],
)

st.markdown("---")
render_step(1, "Open Workspaces", 2)
with st.container(border=True):
    st.markdown("""
Open **Projects, then Workspaces** in Snowsight and paste the prompt below into Cortex Code **within Workspaces**, so the code is written straight into your app files.
""")

render_step(2, "Build the app", 20)

PROMPT_9_1 = """In Workspaces, create a Streamlit app called FILL_RATE_COMMAND_CENTER in MEVO_HOL.ANALYTICS.

First, create a compute pool:
- Name: MEVO_APP_POOL
- Use the CPU_X64_S instance family
- Min and max nodes of 1

The app should use ONLY built-in Streamlit features (no external pip packages like plotly; use st.bar_chart, st.line_chart, st.metric and st.dataframe instead). This avoids needing External Access Integrations, which are restricted on trial accounts.

Build 2 pages:

PAGE 1 - Fill Rate Command Center:
- KPI cards: fill rate MTD vs 94% target (red if below), total sales MTD, short-shipped units MTD, total penalty exposure MTD, number of HIGH risk SKUs
- Line chart: monthly network fill rate for the last 18 months from GOLD.FACT_ORDER_LINE_FILL
- Bar chart: short-shipped units by product line for the last 3 months
- Table: contracted customers below target this month from GOLD.CUSTOMER_MONTHLY_FILL with penalty exposure
- Table: HIGH and MEDIUM risk SKUs from GOLD.SKU_STOCK_RISK
- Use the latest ORDER_DATE in the data as "today"
- Use st.bar_chart and st.line_chart for visualizations (NOT plotly)
- Use st.metric for KPI cards
- Use st.dataframe for tables

PAGE 2 - Ask the Fill Rate Assistant:
- A chat interface using MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT via the Cortex Agents API
- Sidebar with summary stats from the data and 4 example questions as buttons

Important:
- Use st.connection("snowflake") for the connection. Do NOT use get_active_session()
- Do NOT include plotly or any external packages in dependencies
- Only use Streamlit built-in chart types (st.bar_chart, st.line_chart, st.area_chart)
- Make it visually clean with st.columns for layout

Generate all the app code."""

render_prompt("Prompt 9.1", "Create the Command Center App", PROMPT_9_1)
render_expected("A running app preview with KPI cards (fill rate MTD in red, below 94%) and a chat page that answers through MEVO_FILL_RATE_AGENT. The compute pool takes 2 to 5 minutes to start.")
render_troubleshoot([
    ("*No module named plotly*", "Ask: *Replace plotly with st.line_chart and st.bar_chart.*"),
    ("Compute pool stuck starting", "Wait up to 5 minutes. Trial accounts provision nodes on demand."),
    ("Chat page errors on the agent call", "Ask CoCo to call the agent with SNOWFLAKE.CORTEX.DATA_AGENT_RUN through the connection, and show the error."),
])

render_presenter("""
**Timing:** budget 30 min. The compute pool start is the slowest part; start the prompt, then explain the app while it provisions.
""")

st.success("""
:material/rocket_launch: **Preview and deploy.** Click **Run** in the top-right of the Workspaces editor to preview, then **Deploy** to publish it for roles you grant.
Switch to `MEVO_SUPPLY_CHAIN` and reload to watch the row access and masking policies apply inside the app.
""")

render_explanation("Why no plotly or external packages?", """
Trial accounts restrict External Access Integrations, which the container runtime needs to download pip packages. Built-in
`st.bar_chart`, `st.line_chart`, `st.metric` and `st.dataframe` work on every runtime with no configuration.
""")

render_key_concepts([
    {"term": "Compute Pool", "definition": "Managed container nodes for the Streamlit container runtime. A single CPU_X64_S node is plenty for a team app."},
    {"term": "Same governance", "definition": "The app runs as the viewer, so the policies from Session 7 apply here too."},
])

render_what_you_built([
    "MEVO_APP_POOL compute pool",
    "FILL_RATE_COMMAND_CENTER: KPI page + agent chat page",
])
