import streamlit as st

from components import render_hero

render_hero(
    "Wednesday, December 16, 2026 · 9:00 AM to 4:00 PM",
    "Workshop agenda",
    "<b>Morning:</b> materials, then Lab 1 (the assistant) and Lab 3 Part A (the dashboard). <b>Afternoon:</b> ML with Michelle Li, then Lab 2 (the forecast), then AI for BI. Every lab builds on the same data.",
    ["☕ 8:45 arrival", "🛠 10:30 Lab 1 + Lab 3 A", "🍽 12:00 lunch", "🎓 1:00 Michelle Li", "📈 2:00 Lab 2", "💬 3:00 AI for BI"],
)

AGENDA = [
    ("8:45 AM", "Arrival & Coffee", None, None),
    ("9:00 AM", "Welcome: Mevotech's north star, the fill-rate problem, setup check", None, None),
    ("9:15 AM", "AI for the Data Platform Team: CoCo, skills, plugins, data engineering and semantic layers (materials)", "60 min", "M"),
    ("10:15 AM", ":orange-badge[BREAK]", None, None),
    ("10:30 AM", "Lab 1: Build the Fill-Rate Assistant (CoCo, skills, Gold, semantic view, search, agent, CoWork, governance)", "75 min", "L1"),
    ("11:45 AM", "Lab 3, Part A: Build and share the fill-rate dashboard (Snowflake Dashboards in CoWork)", "15 min", "L3"),
    ("12:00 PM", ":orange-badge[LUNCH]", None, None),
    ("1:00 PM", "ML in Snowflake with Michelle Li (materials and ML Studio demo)", "60 min", "M"),
    ("2:00 PM", "Lab 2: Predict Next Quarter's Sales (notebook, forecast, test vs planners, plug into the agent)", "60 min", "L2"),
    ("3:00 PM", "AI for BI: CoWork, Cortex Sense and Snowflake Dashboards (materials and demo; App Runtime demo from Lab 3, Part B)", "60 min", "M"),
    ("4:00 PM", "Questions & next steps", None, None),
]

for time, title, duration, session_num in AGENDA:
    col1, col2 = st.columns([1, 4])
    col1.markdown(f"**{time}**")
    if session_num:
        col2.markdown(f":material/play_circle: **{title}** :gray-badge[{duration}]")
    elif "BREAK" in title or "LUNCH" in title:
        col2.markdown(f"{title}")
    else:
        col2.markdown(f":gray[{title}]")

st.space("medium")

st.markdown("##### What you'll build by end of day")
st.markdown("""
| Object Type | Count | Examples |
|-------------|-------|---------|
| **Bronze tables** | 12 | RAW_SALES_ORDER_LINES, RAW_CUSTOMERS, RAW_INVENTORY_SNAPSHOTS, CUSTOMER_CONTRACTS |
| **Silver + Gold tables** | 11 | SILVER.ORDER_LINES, GOLD.FACT_ORDER_LINE_FILL, GOLD.CUSTOMER_MONTHLY_FILL, GOLD.SKU_STOCK_RISK |
| **Notebook** | 1 | FILL_RATE_ANALYTICS: root cause, at-risk SKUs, sales forecast |
| **Semantic View** | 1 | MEVO_FILL_RATE_SV with fill rate, penalty exposure and MTD/YTD metrics |
| **Cortex Search Service** | 1 | MEVO_KNOWLEDGE_SEARCH over contracts, case notes and supplier reports |
| **Cortex Agent** | 1 | MEVO_FILL_RATE_AGENT with Analyst + Search + custom tool |
| **Governance policies** | 2 | Margin masking + region row access for Finance and Supply Chain roles |
| **Dashboard + Streamlit app** | 1 each | Mevotech Fill Rate dashboard (shared into CoWork), FILL_RATE_COMMAND_CENTER |
| **CoCo plugin** | 1 | mevotech-bi: AGENTS.md, a standards skill, a drop-protection hook and a review subagent |
""")

st.space("small")

st.markdown("##### Who's in the room")
st.markdown("""
- **Mevotech BI team** (developers, analysts, tech lead): hands-on all day
- **Enterprise Architecture**: listening, architecture Q&A
- **Snowflake**: Carson Walker (Solution Engineering), Shaw Liu (Account Executive) and Michelle Li (data scientist, Session 5)
""")

st.markdown("##### Location")
with st.container(border=True):
    st.markdown("""
:material/location_on: **Mevotech office, 6725 Airport Rd, Mississauga, ON**

Wednesday, December 16, 2026: 9:00 AM to 4:00 PM. Lunch provided.
""")
