import streamlit as st

st.title("Workshop agenda")
st.markdown("Wednesday, December 16, 2026: 9:00 AM to 4:00 PM. **Morning:** data ingestion, data engineering, and data prep, notebooks and ML. **Afternoon:** AI for the business, then Skills & Plugins for the BI team. Each session is about 10 minutes of concepts, a short live demo, then hands-on.")

AGENDA = [
    ("8:45 AM", "Arrival & Coffee", None, None),
    ("9:00 AM", "Welcome, the fill-rate story, environment check", None, None),
    ("9:30 AM", "Session 1: Bronze: Land the Raw Data", "30 min", "1"),
    ("10:00 AM", "Session 2: Silver & Gold with Dynamic Tables + Streams", "45 min", "2"),
    ("10:45 AM", ":orange-badge[BREAK]", None, None),
    ("11:00 AM", "Session 3: Notebooks: Python + SQL Analytics & ML", "60 min", "3"),
    ("12:00 PM", ":orange-badge[LUNCH]", None, None),
    ("1:00 PM", "Session 4: Semantic View (fast build on Gold)", "30 min", "4"),
    ("1:30 PM", "Session 5: Cortex Search over contracts & case notes", "20 min", "5"),
    ("1:50 PM", "Session 6: Cortex Agent", "25 min", "6"),
    ("2:15 PM", "Session 7: CoWork for Finance & Supply Chain + Governance", "30 min", "7"),
    ("2:45 PM", ":orange-badge[BREAK]", None, None),
    ("2:55 PM", "Session 8: Dashboards & Apps (Snowflake Dashboards, Streamlit, App Runtime demo)", "30 min", "8"),
    ("3:25 PM", "Session 9: Skills & Plugins for the BI Team", "25 min", "9"),
    ("3:50 PM", "Wrap-up, Q&A and next steps", "10 min", "S"),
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
| **Dynamic Tables (Silver + Gold)** | 8+ | SILVER.ORDER_LINES, GOLD.FACT_ORDER_LINE_FILL, GOLD.CUSTOMER_MONTHLY_FILL, GOLD.SKU_STOCK_RISK |
| **Stream + Task** | 1 each | Red-flag short-ship alerts as new orders land |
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
- **Snowflake**: Carson Walker (Solution Engineering) and Shaw Liu (Account Executive)
""")

st.markdown("##### Location")
with st.container(border=True):
    st.markdown("""
:material/location_on: **Mevotech office, 6725 Airport Rd, Mississauga, ON**

Wednesday, December 16, 2026: 9:00 AM to 4:00 PM. Lunch provided.
""")
