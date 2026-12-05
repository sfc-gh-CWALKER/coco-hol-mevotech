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
The flow follows the BI team's end-to-end workflow, **source to Bronze to Silver to Gold to AI**. The morning (Sessions 1 to 3) is CoCo setup, data ingestion, prep and ML; the afternoon (Sessions 4 to 8) is AI for the business:

**1. CoCo, Skills & Plugins**: tour CoCo Desktop and CoCo in Snowsight, then set up the team's AGENTS.md, a standards skill, a safety hook and a review agent, used all day.

**2. Land & Prepare**: land raw ERP and Salesforce extracts in Bronze, then build Silver and Gold fill-rate tables to your standards.

**3. Notebooks, Python & ML**: Supply Chain root cause and at-risk SKUs, Finance customer risk, and a next-quarter sales forecast.

**4. Semantic Views, Ontology & Cortex Sense**: fill rate, penalty exposure, MTD/YTD and top sales defined once.

**5. Cortex Search**: search over contracts, case notes and supplier delay reports.

**6. Cortex Agent**: one agent for "what", "why" and "what can we do".

**7. CoWork + Governance**: Finance and Supply Chain ask the same question and see only what their role allows.

**8. Dashboards & Apps**: a Snowflake Dashboard in CoWork, a Streamlit command center, and a look at App Runtime.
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
