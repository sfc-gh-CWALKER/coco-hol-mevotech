import streamlit as st

st.title("Mevotech Fill Rate Intelligence Lab")
st.markdown("From raw ERP data to an AI agent your business can trust: a hands-on Snowflake day for the Mevotech BI team, built around the KPI you care about most, **order fill rate**.")

st.space("small")

col1, col2, col3 = st.columns(3)
col1.metric("Sessions", "9", help="8 core hands-on sessions plus 1 optional")
col2.metric("Prompts", "26", help="Copy-and-paste prompts across all sessions")
col3.metric("Duration", "Full day", help="9:00 AM to 4:00 PM")

st.space("medium")

st.markdown("#### How this workshop works")

st.markdown("""
Every session follows the same rhythm: **a short concept walk-through, a live demo, then you build it yourself**.
Each section has **numbered prompts** that you copy and paste into the right tool:

- **Cortex Code (CoCo Desktop or Snowsight)**: builds pipelines, notebooks, semantic views, agents and skills
- **Snowflake Notebooks**: Python + SQL analytics and ML
- **Snowflake CoWork**: business-user experience on top of the agent you build

Every session builds on the one before, so run them in order. One dataset is used all day and it lives in `MEVO_HOL`.
""")

st.space("small")

st.markdown("#### The scenario")
with st.container(border=True):
    st.markdown("""
Mevotech engineers steering, suspension and driveline parts for technicians, including control arms, ball joints, tie rods,
stabilizer links, wheel hub assemblies and TTX brake pads, under the **TTX, Supreme and Original Grade** brands.
The business model is **build-to-stock**: product sourced from China, India and Taiwan with 2 to 4 month lead times has to be
on the shelf and ready to ship the **same or next day** when a distributor, retailer or fleet places an order.

The measure of that promise is **fill rate = units shipped / units ordered**. The target is **94%**. Below that is a red flag,
contracted customers can apply financial penalties, and everyone else may simply take their business elsewhere.

In this lab's data the network is running **~92%**, one contracted fleet account is sliding well below its 95% target, and a
supplier delay on wheel hub assemblies is starting to hurt. Today you'll build everything needed to see it, explain it, and act on it.

| Data type | Examples |
|-----------|---------|
| **Structured** | Customers (with contract targets and penalty rates), products, suppliers, warehouses, sales orders and order lines (ordered vs shipped), purchase orders |
| **Unstructured** | Customer contract and policy clauses, short-ship case notes from Customer Service, supplier delay reports |
| **Time series** | Weekly inventory snapshots, monthly planner forecasts, two years of daily order history |
""")

st.space("small")

st.markdown("#### What we're building")

with st.container(border=True):
    st.markdown("""
The flow follows the BI team's end-to-end workflow, **source to Bronze to Silver to Gold to AI**. The morning (Sessions 1 to 3) is data ingestion, engineering, and prep, notebooks and ML; the afternoon (Sessions 4 to 9) is AI for the business:

**1. Bronze**: land raw ERP and Salesforce extracts exactly as they arrive, with record source and load timestamp.

**2. Silver & Gold with Dynamic Tables**: declarative pipelines that clean, dedupe and model fill rate, plus a Stream and Task for red-flag alerts.

**3. Notebooks**: Python + SQL for fill-rate root cause, at-risk SKUs, and a next-quarter sales forecast.

**4. Semantic View**: governed business definitions of fill rate, short-shipped units, penalty exposure and MTD/YTD sales.

**5. Cortex Search**: search over contracts, case notes and supplier delay reports.

**6. Cortex Agent**: one agent that answers "what" from the numbers and "why" from the documents.

**7. CoWork + Governance**: the business-user experience, with finance and supply chain seeing only what they should.

**8. Dashboards & Apps**: build a Snowflake Dashboard and share it into CoWork, build a Streamlit command center, and see a full web app on Snowflake App Runtime.

**9. Skills & Plugins**: teach CoCo your team's standards with AGENTS.md, a skill, and a plugin with a safety hook and a review subagent.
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
