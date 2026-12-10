import streamlit as st

st.title("Mevotech Fill Rate Intelligence Lab")
st.markdown("A hands-on Snowflake day for the Mevotech BI team, built around the KPI that matters most: **order fill rate**.")

st.space("small")

col1, col2, col3 = st.columns(3)
col1.metric("Sessions", "8", help="Morning: CoCo, data, semantic views and search. Afternoon: ML, agent, CoWork and apps")
col2.metric("Prompts", "26", help="Copy-and-paste prompts across all sessions")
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
| 1 | CoWork for Finance and Supply Chain: top sales, MTD, YTD, with BI in control | Sessions 3, 6, 7 |
| 2 | Notebooks with Python and SQL, with use cases by business area | Session 5 |
| 3 | Skills for the BI team | Session 1 |
| 4 | An ML model or agent on sales data (next quarter's sales) | Sessions 5, 6 |
| 5 | Semantic views in more depth | Session 3 |
| 6 | Data governance and cost control | Session 7; cost control at the end if time |
""")

st.markdown("#### 3. The day, end to end")
with st.container(border=True):
    st.markdown("""
**ERP and Salesforce files → Bronze → Silver and Gold**, then Gold feeds two branches:
**Notebook: root cause, risk and ML forecast**, and **Semantic view → Search + Agent → CoWork → Dashboard and app**.

**1. CoCo, Skills & Plugins** (9:15): tour CoCo Desktop and CoCo in Snowsight, then set up the team's AGENTS.md, a standards skill, a safety hook and a review agent, used all day.

**2. Land & Prepare** (10:30): land raw ERP and Salesforce extracts in Bronze, then build Silver and Gold fill-rate tables to your standards.

**3. Semantic Views, Ontology & Cortex Sense** (11:00): fill rate, penalty exposure, MTD/YTD and top sales defined once.

**4. Cortex Search** (11:45): search over contracts, case notes and supplier delay reports.

**5. Notebooks, Python & ML** (1:00, with Michelle Li): Supply Chain root cause and at-risk SKUs, Finance customer risk, and a next-quarter sales forecast.

**6. Cortex Agent** (2:00): one agent for "what", "why" and "what can we do".

**7. CoWork + Governance** (2:45): Finance and Supply Chain ask the same question and see only what their role allows.

**8. Dashboards & Apps** (3:15): a Snowflake Dashboard in CoWork, a Streamlit command center, and a look at App Runtime.

**Format:** every session starts with a short set of materials, then moves straight into hands-on, with numbered prompts you copy into CoCo.
Every session builds on the one before, so run them in order; each has a catch-up prompt if you fall behind.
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
- **Cortex Code** in Snowsight (no install) and **Cortex Code Desktop** connected to your trial account. You'll use both during the day.
- Cross-region inference enabled (one SQL statement in Getting Started)
""")

st.space("medium")
st.caption("Built for Mevotech LP, Wednesday December 16, 2026  :material/location_on:  Mevotech office, 6725 Airport Rd, Mississauga, ON")
