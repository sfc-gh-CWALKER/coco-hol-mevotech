import streamlit as st
from components import render_hero, render_findings, render_before_after, BRAND_BLUE, BRAND_AMBER, BRAND_DARK

render_hero(
    "Mevotech x Snowflake · 3:45 PM",
    "Wrap-up and Next Steps",
    "In one day the BI team went from raw ERP and Salesforce extracts to a governed assistant, a shared dashboard and a tested forecast, all on <b>one fill-rate number everyone trusts</b>. Here's what we found, and how to turn it into production value.",
    ["🏁 Fill rate <b>~92%</b> vs 94%", "🔧 Fix Wheel Hub → <b>~95%</b>", "💰 <b>~$1M</b> recoverable", "📈 Q1 2027 <b>~$10.7M</b>"],
)

# ---------------------------------------------------------------- What we found
st.markdown("#### :material/insights: What we found today")
render_findings([
    {"big": "~95%", "label": "fill rate if Wheel Hub shortages were fixed · Lab 1", "color": BRAND_BLUE,
     "what": "One product line, <b>Wheel Hub Assemblies</b>, explains the miss below 94%.",
     "action": "Put the expedite budget and safety stock on Wheel Hub first.", "who": "Supply Chain"},
    {"big": "~½", "label": "of short units trace to one supplier · Labs 1 and 3", "color": BRAND_DARK,
     "what": "<b>Pune Precision Bearings</b>, backed by its own delay reports.",
     "action": "A supplier review and a dual-source decision for hub assemblies.", "who": "Procurement"},
    {"big": "$152K", "label": "contract penalty exposure, Aug to Nov · Lab 1", "color": BRAND_AMBER,
     "what": "<b>9 contracted customers</b> below target, Keystone Fleet Parts first.",
     "action": "Allocate scarce stock to accounts with penalty clauses first.", "who": "Sales + Supply Chain"},
    {"big": "~$10.7M", "label": "tested Q1 2027 sales forecast · Lab 3", "color": "#1B5A94",
     "what": "ML + the planners beat either alone on several lines (TTX ~2% error).",
     "action": "Use it as the Q1 baseline; plan Wheel Hub toward the top of its range.", "who": "Finance + Demand Planning"},
])

st.markdown("#### :material/compare_arrows: What changed for Mevotech")
render_before_after([
    ("Three fill-rate numbers in three reports", "<b>One governed definition</b>, the same in CoWork, the dashboard and Power BI"),
    ("Questions to BI by ticket, answers days later", "<b>Finance and Supply Chain self-serve</b> in CoWork, each seeing only what they should"),
    ("The <i>why</i> buried in contracts and supplier emails", "<b>The why on demand:</b> numbers and documents in one answer"),
    ("Next quarter from an unscored spreadsheet", "<b>A tested forecast with a range</b>, built with the planners, not instead of them"),
])

st.space("small")

# ---------------------------------------------------------------- Next steps (matches the deck)
st.markdown("#### :material/flag: Three steps to turn today into production value")
_STEPS = [
    ("1", "Pick a pilot", "Choose one fill-rate use case on <b>real Mevotech data</b>, with an owner and a success measure.", BRAND_BLUE),
    ("2", "Review the architecture", "Where the data lands, who owns the semantic view, and how roles map to Finance and Supply Chain.", BRAND_DARK),
    ("3", "Book a working session", "Within <b>two weeks</b>, so the momentum from today doesn't fade.", BRAND_AMBER),
]
st.html('<div style="display:flex;gap:14px;flex-wrap:wrap;margin:6px 0 4px">' + "".join(
    f'<div style="flex:1;min-width:220px;background:#fff;border:1px solid #E3E6EA;border-top:5px solid {c};border-radius:12px;padding:16px 18px">'
    f'<div style="font-size:2rem;font-weight:800;color:{c};line-height:1">{n}</div>'
    f'<div style="font-weight:800;font-size:1.08rem;margin:6px 0 4px;color:#24282B">{t}</div>'
    f'<div style="font-size:.92rem;color:#4A4F55">{d}</div></div>' for n, t, d, c in _STEPS) + "</div>")

st.space("small")

# ---------------------------------------------------------------- Pilot options
st.markdown("#### :material/rocket_launch: Pilot options")
st.caption("Each one reuses what you built today. Pick one or two before we leave the room.")
_PILOTS = [
    (":material/dataset:", "Fill rate on production data",
     "Point today's Silver and Gold tables at Mevotech's production ERP and Salesforce data, and put the agent in CoWork for Finance and Supply Chain.",
     "Finance signs off the fill-rate and penalty definitions; the agent answers the Lab 1 CoWork questions on real data."),
    (":material/notifications_active:", "Morning red-flag brief",
     "A scheduled CoWork automation or Snowflake task that sends Supply Chain the customers and SKUs at risk every weekday at 9 AM.",
     "Used in the Monday Supply Chain review for four weeks running."),
    (":material/trending_up:", "Q1 forecast with the planners",
     "Run the Lab 3 notebook monthly on production data, with the planners' Excel as an input, and publish it to the dashboard.",
     "Holdout error tracked per line each month; the planners agree which lines use ML + planner."),
    (":material/local_shipping:", "Wheel Hub and Pune supplier watch",
     "A dashboard tab and agent questions focused on Wheel Hub stock cover, open POs and Pune delivery dates.",
     "Wheel Hub fill rate back above 94% for a full month."),
]
cols = st.columns(2)
for i, (icon, title, scope, success) in enumerate(_PILOTS):
    with cols[i % 2].container(border=True):
        st.markdown(f"##### {icon} {title}")
        st.markdown(scope)
        st.markdown(f":green[:material/check_circle:] **Success looks like:** {success}")

st.space("small")

# ---------------------------------------------------------------- Optional topics
st.markdown("#### :material/explore: Optional deep dives, on request")
st.caption("Not covered in the labs. Happy to demo any of these in a follow-up session.")
with st.expander(":material/forum: The agent in Microsoft Teams and M365 Copilot"):
    st.markdown("""The Snowflake Cortex Agents app for Teams and M365 Copilot calls the **same MEVO_FILL_RATE_AGENT** you built today.
Sign-in uses **Entra ID**, so every answer runs as the user, with the same masking and row access. Microsoft stays the front door; Snowflake stays the governed data and AI layer.""")
with st.expander(":material/hub: Your agent in any MCP client"):
    st.markdown("A **Snowflake-managed MCP server** exposes the agent and the search service to any MCP-capable tool, with RBAC deciding who can call each one. Try it:")
    st.code("In MEVO_HOL.ANALYTICS, create a Snowflake-managed MCP server MEVO_MCP that exposes MEVO_FILL_RATE_AGENT and MEVO_KNOWLEDGE_SEARCH, grant USAGE to MEVO_FINANCE, and show me the MCP server URL.", language="text", wrap_lines=True)
with st.expander(":material/inventory: Long-term backups in Snowflake"):
    st.markdown("""**Backup policies and backup sets** take scheduled backups of a table, schema or database and keep them for years, with an optional **retention lock** (Business Critical) for compliance.""")
    st.code("""CREATE BACKUP POLICY monthly_7yr
  SCHEDULE = 'USING CRON 0 2 1 * * America/Toronto'
  EXPIRE_AFTER_DAYS = 2557;
CREATE BACKUP SET mevo_hol_monthly
  FOR DATABASE MEVO_HOL WITH BACKUP POLICY monthly_7yr;""", language="sql")
with st.expander(":material/savings: An account health check (read-only)"):
    st.markdown("Run this in CoCo with a read-only role. It reports, it doesn't change anything:")
    st.code("Review this Snowflake account's last 30 days: warehouse sizing and Gen2 eligibility, auto-suspend settings, resource monitors and budgets, inactive users, users with ACCOUNTADMIN or SECURITYADMIN, and Trust Center findings. Produce a prioritized list with evidence and the exact SQL for each fix. Do NOT execute any changes.", language="text", wrap_lines=True)

st.space("small")

# ---------------------------------------------------------------- Keep going
with st.container(border=True):
    st.markdown("""#### :material/school: Keep going after today
- **Everything you built stays in your trial account** (30 days): `MEVO_HOL`, the agent, the dashboard, the notebook and the mevotech-bi plugin. Repoint them at your own data.
- **This lab guide stays online**, so you can rerun any step.
- **Bring what you build** to your next session with the Snowflake team.""")
