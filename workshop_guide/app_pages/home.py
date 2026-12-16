import streamlit as st
from components import render_hero, render_trial_link, BRAND_BLUE, BRAND_AMBER, BRAND_DARK

render_hero(
    "Mevotech x Snowflake · Wednesday, December 16, 2026",
    "Fill Rate Intelligence Lab",
    "A hands-on day for the Mevotech BI team, built around the KPI that matters most: <b>order fill rate, 94% or better</b>. Every lab runs on the same governed data, so by 4 PM you have one assistant, one forecast and one dashboard.",
    ["🏁 Target <b>94%</b>", "📦 22,000+ SKUs, same-day ship", "🧪 3 hands-on labs", "💬 40+ copy-paste prompts", "☁️ Azure East US trial"],
)

render_trial_link()

_DAY = [
    ("9:15", "Materials", "AI for the data platform team", "#5F6366"),
    ("10:30", "Lab 1", "Build the Fill-Rate Assistant", BRAND_BLUE),
    ("11:45", "Lab 3 A", "Fill-rate dashboard", BRAND_BLUE),
    ("12:00", "Lunch", "", "#D9D8D6"),
    ("1:00", "Michelle Li", "ML in Snowflake", "#5F6366"),
    ("2:00", "Lab 2", "Predict next quarter", BRAND_BLUE),
    ("3:00", "AI for BI", "CoWork, Cortex Sense, Dashboards", "#5F6366"),
]
st.html('<div style="display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 18px">' + "".join(
    f'<div style="flex:1;min-width:120px;background:{c};color:{"#24282B" if c == "#D9D8D6" else "#fff"};border-radius:10px;padding:10px 12px">'
    f'<div style="font-size:.75rem;opacity:.85;font-weight:600">{t}</div><div style="font-weight:800;font-size:1.02rem">{n}</div>'
    f'<div style="font-size:.8rem;opacity:.9">{d}</div></div>' for t, n, d, c in _DAY) + "</div>")

st.space("small")

col1, col2, col3 = st.columns(3)
col1.metric("Hands-on labs", "3", help="Morning: Lab 1 (75 min) CoCo, skills, semantic view, agent, CoWork, governance, then Lab 3 Part A (15 min) the dashboard. Afternoon: Lab 2 (60 min) notebook and ML forecast")
col2.metric("Lab prompts", "40+", help="Copy-and-paste build prompts plus read-only Look at the output prompts, across all three labs")
col3.metric("Duration", "Full day", help="9:00 AM to 4:00 PM")

st.space("medium")

st.markdown("#### 1. Why we're here")
with st.container(border=True):
    st.markdown("""
**Mevotech's vision:** *"We will revolutionize the technician's experience by providing superior solutions the Mevotech way."*

**The business problem.** Mevotech ships same-day from stock across 22,000+ driveline, steering and suspension parts and its TTX brakes.
That promise depends on having the right part on the shelf before the order arrives, so **fill rate is the KPI that matters most: 94% or better**.
Finance and Supply Chain can't self-serve, forecasts are built by hand, and the "why" behind a short shipment sits in contracts and case notes, not in tables.

**North star for the day:** *give the BI team the skills to deliver governed, AI-ready fill-rate data in Snowflake, so every order ships complete and Finance and Supply Chain get answers themselves.*

The lab data uses Mevotech's own terms: brands **TTX, Supreme and Original Grade**; product lines **Control Arms, Ball Joints, Stabilizer Links,
Outer and Inner Tie Rods, Wheel Hub Assemblies and TTX Brake Pads**. In the data the network runs about **92%**, a contracted fleet account is sliding
below its 95% target, and a supplier delay on wheel hub assemblies is starting to hurt.
""")

st.markdown("#### 2. What you asked for")
with st.container(border=True):
    st.markdown("""
| # | Your ask | Where it's covered |
|---|---|---|
| 1 | CoWork for Finance and Supply Chain: top sales, MTD, YTD, with BI in control | Lab 1, Steps 4, 6, 7, 8; Lab 3, Part A (dashboard in CoWork) |
| 2 | Notebooks with Python and SQL, with use cases by business area | Lab 2, Steps 0 to 2 |
| 3 | Skills for the BI team | Lab 1, Steps 1 and 2 |
| 4 | An ML model or agent on sales data (next quarter's sales) | Lab 2, Steps 3 to 8 |
| 5 | Semantic views in more depth | Lab 1, Step 4 |
| 6 | Data governance and cost control | Lab 1, Step 8; cost control in the Lab 1 stretch goals |
""")

st.markdown("#### 3. The day, end to end")
with st.container(border=True):
    st.markdown("""
**ERP and Salesforce files → Bronze → Silver and Gold**, then Gold feeds two branches:
**Notebook: root cause, risk and ML forecast**, and **Semantic view → Search + Agent → CoWork → Dashboard and app**.

**9:15 Materials: AI for the data platform team.** CoCo, skills and plugins, data engineering, semantic layers.

**10:30 Lab 1: Build the Fill-Rate Assistant (75 min), then Lab 3 Part A: the fill-rate dashboard (15 min).** Team AGENTS.md, a standards skill and a safety-hook plugin; Gold fill-rate tables built with the skill; a semantic view with synonyms and verified queries; search over contracts and case notes; an agent; and masking and row access so Finance and Supply Chain get different answers to the same CoWork question.

**1:00 Materials: ML in Snowflake with Michelle Li.** The ML lifecycle, notebooks, ML Studio.

**2:00 Lab 2: Predict Next Quarter's Sales (60 min).** A notebook on the same Gold data: fill-rate trend and root cause, then a forecast tested against the planners' Excel forecast, combined with it, saved to Gold and added to the morning's agent.

**3:00 Materials and demo: AI for BI.** CoWork, Cortex Sense and Snowflake Dashboards on what you built.

**Format:** an hour of materials, then a hands-on lab, twice. In the labs you copy numbered prompts into CoCo.
Order: Lab 1, then Lab 3 Part A before lunch, then Lab 2 after Michelle. Each lab builds on the one before, and every lab step shows the quickstart it's based on. The numbered session pages under **Reference modules** go deeper on each topic.
""")

st.markdown("#### 4. What we're hoping to show")
with st.container(border=True):
    st.markdown("""
1. **Faster delivery for a small BI team.** CoCo writes the pipeline, notebook and agent from plain-English prompts, following your standards.
2. **One governed source of truth.** Fill rate is defined once and means the same thing in the notebook, the agent, CoWork and the dashboard.
3. **Self-service without losing control.** Finance and Supply Chain ask their own questions, and BI still owns the data, model and access.
4. **From reporting to prediction.** The next-quarter forecast shows where fill rate is heading.
5. **A clear path to production.** Everything built today can be re-pointed at Mevotech's own data.
""")

st.space("small")

st.markdown("#### Prerequisites")
with st.container(border=True):
    st.markdown("""
- A Snowflake trial account with **ACCOUNTADMIN** (see **Getting Started**)
- **Cortex Code** in Snowsight (no install) and **Cortex Code Desktop** connected to your trial account. You'll use both during the day. **Can't install Desktop?** Every lab also works in CoCo in Snowsight; look for the *No CoCo Desktop?* boxes in Lab 1.
- Cross-region inference enabled (one SQL statement in Getting Started)
""")

st.space("medium")
st.caption("Built for Mevotech LP, Wednesday December 16, 2026  :material/location_on:  Mevotech office, 6725 Airport Rd, Mississauga, ON")
