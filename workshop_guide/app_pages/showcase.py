import streamlit as st

st.title("Showcase, Q&A & Next Steps")
st.markdown("3:30 PM. Short Snowflake-led demos of features beyond today's labs, each tied to something Mevotech has raised, followed by open Q&A and agreeing on the first pilot.")

st.space("small")

c1, c2 = st.columns(2)

with c1:
    with st.container(border=True):
        st.markdown("#### :material/receipt_long: Invoice extraction with AI_EXTRACT")
        st.markdown("""
**You asked:** "Can Document AI scan our invoices?"

Drop supplier invoices (PDF) on a stage and extract invoice number, supplier, PO number, line items and totals into a table with one SQL function,
then match them to `PURCHASE_ORDERS`. *Bring 10 to 20 sample invoices to make this real on your own documents.*
""")

    with st.container(border=True):
        st.markdown("#### :material/forum: The agent in Microsoft Teams & M365 Copilot")
        st.markdown("""
**You're rolling out Copilot to business users.** The Snowflake Cortex Agents app for Teams and M365 Copilot calls the **same
MEVO_FILL_RATE_AGENT** you built today. Authentication uses **Entra ID External OAuth**, so every answer runs as the user, with
the same masking and row access. Microsoft stays the front door, and Snowflake stays the governed data and AI layer.
""")

    with st.container(border=True):
        st.markdown("#### :material/bar_chart: Power BI on the semantic layer")
        st.markdown("""
**Power BI stays.** Semantic View Autopilot can **ingest your existing `.pbit` / `.pbix` files** and convert relationships and
DAX measures into semantic view metrics (GA August 2026). Your Power BI logic then becomes usable by agents, CoWork and Teams
without re-modeling, and Power BI keeps reading curated Gold instead of raw Data Vault.
""")

with c2:
    with st.container(border=True):
        st.markdown("#### :material/inventory: 7-year backups natively in Snowflake")
        st.markdown("""
**You asked:** "Can we keep monthly and annual copies for 7 years, like Cohesity?"

**Backup sets + backup policies** take scheduled backups of a table, schema or database with an expiry of up to ~10 years.
An optional **retention lock** (Business Critical) makes them undeletable for compliance.

```sql
CREATE BACKUP POLICY monthly_7yr
  SCHEDULE = 'USING CRON 0 2 1 * * America/Toronto'
  EXPIRE_AFTER_DAYS = 2557;
CREATE BACKUP SET raw_vault_monthly
  FOR DATABASE MY_RAW_VAULT_DB WITH BACKUP POLICY monthly_7yr;
```
""")

    with st.container(border=True):
        st.markdown("#### :material/savings: Cost & performance quick wins")
        st.markdown("""
Common health-check wins: **Gen2 warehouses**, right-sizing ETL warehouses, **budgets and resource monitors**, and reviewing
Power BI caching and query patterns. Moving Power BI from the raw layer onto Gold Dynamic Tables reduces both cost and complexity.
Your Snowflake team will review your account's specific findings with you separately.
""")

st.space("medium")

st.markdown("#### :material/flag: Agree on the first pilot")
st.caption("Pick one or two with clear owners and success criteria before we leave the room.")

pilots = [
    ("Fill Rate Gold layer + agent on production data", "Repoint today's Silver/Gold Dynamic Tables at the production raw layer; MEVO_FILL_RATE_AGENT in CoWork for Finance & Supply Chain", "Agent answers the 8 CoWork questions on real data; finance signs off fill-rate and penalty definitions"),
    ("Daily red-flag brief", "Procedure + task from Session 7 on production Gold, emailed or posted to Teams at 7 AM", "Used by Supply Chain Monday reviews for 4 weeks"),
    ("Power BI semantic model to Semantic View", "Autopilot ingestion of 1 to 2 key Power BI models", "Metrics match the Power BI numbers; the same view powers the agent"),
    ("Invoice extraction", "AI_EXTRACT on a sample of supplier invoices matched to POs", "Field accuracy target agreed with AP; hours saved per month"),
    ("Backups for compliance", "Backup policy + sets for the 7-year monthly/annual requirement", "Restore test passes; Cohesity scope reduced"),
]
for title, scope, success in pilots:
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.markdown(f":material/build: {scope}")
        st.markdown(f":material/check_circle: *Success:* {success}")

st.space("small")
st.markdown("#### :material/school: Keep going")
st.markdown("""
- Everything you built today stays in your trial account. Take `MEVO_HOL`, the notebook and the skill, and repoint them at your own data.
- Ask about **AI-focused training** options with the upcoming renewal (instructor-led and on-demand, one course per person with train-the-trainer).
- Monthly office hours with Carson and Shaw continue. Bring what you build.
""")
