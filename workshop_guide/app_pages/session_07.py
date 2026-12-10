import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_presenter

render_session_header(7, "CoWork for Finance & Supply Chain + Governance", "2:45 PM", "30 min", "Two business roles, masking and row access, and the same CoWork question answered (and redacted) per role")

render_technologies_used([
    {"name": "Snowflake CoWork", "description": "A conversational app for business users. They ask questions, and agents answer with tables, charts and citations. Every query runs as the user who asked.", "icon": "group"},
    {"name": "Masking & Row Access Policies", "description": "Policies attached to columns and rows. Agents, CoWork, dashboards and SQL all respect them automatically.", "icon": "shield"},
    {"name": "CoWork Profiles", "description": "Admins decide which agents each group (Finance, Supply Chain, Sales) can use. Profiles control routing, while grants and policies control data.", "icon": "badge"},
])

st.info("""
:material/swap_horiz: **The governed alternative to disconnected Copilot HTML dashboards.** Business users get the same conversational
experience, but **the BI team owns the data, the definitions and the agent**, and every answer traces back to Gold.
""")

render_split(
    you=["Paste 2 prompts", "Open CoWork and ask 8 business questions", "Switch roles to see governance"],
    coco=["Creates Finance and Supply Chain roles and policies", "Proves the policies side by side", "Builds an AI-written daily brief"],
)
render_new_chat()

render_step(1, "Lock down the data by persona", 10)
render_whats_happening("Policies sit on the tables, so every tool (agent, CoWork, dashboards, SQL) obeys them automatically.")

PROMPT_7_1 = """In MEVO_HOL, set up governance for two business personas:

1. Create roles MEVO_FINANCE and MEVO_SUPPLY_CHAIN and grant both to my current user.
2. Grant both roles: USAGE on warehouse MEVO_WH, database MEVO_HOL and schemas SILVER, GOLD, ANALYTICS; SELECT on all tables in SILVER and GOLD; SELECT on semantic view ANALYTICS.MEVO_FILL_RATE_SV; USAGE on search service ANALYTICS.MEVO_KNOWLEDGE_SEARCH, agent ANALYTICS.MEVO_FILL_RATE_AGENT and function ANALYTICS.FILL_RATE_RECOVERY; and database role SNOWFLAKE.CORTEX_USER.
3. Create a masking policy ANALYTICS.MASK_COST_MARGIN (NUMBER) that returns the real value only when CURRENT_ROLE() IN ('ACCOUNTADMIN', 'MEVO_FINANCE') and NULL otherwise. Apply it (ALTER TABLE ... MODIFY COLUMN ... SET MASKING POLICY) to UNIT_COST and GROSS_MARGIN in GOLD.FACT_ORDER_LINE_FILL and UNIT_COST in SILVER.DIM_PRODUCT.
4. Create a mapping table ANALYTICS.REGION_ACCESS (ROLE_NAME, REGION) with rows ('MEVO_SUPPLY_CHAIN','Canada'). Create a row access policy ANALYTICS.RAP_CUSTOMER_REGION on a CUSTOMER_ID argument that allows all rows when CURRENT_ROLE() IN ('ACCOUNTADMIN', 'MEVO_FINANCE'), and otherwise only customers whose REGION in SILVER.DIM_CUSTOMER matches a REGION_ACCESS row for CURRENT_ROLE(). Apply it to CUSTOMER_ID on GOLD.FACT_ORDER_LINE_FILL and GOLD.CUSTOMER_MONTHLY_FILL.
5. Prove it: run the same query (fill rate, total sales and gross margin by REGION for 2026) twice using EXECUTE USING POLICY_CONTEXT(CURRENT_ROLE => 'MEVO_FINANCE') and then POLICY_CONTEXT(CURRENT_ROLE => 'MEVO_SUPPLY_CHAIN'), and show both results side by side.

Execute all SQL."""

render_prompt("Prompt 7.1", "Governance: Masking + Row Access by Persona", PROMPT_7_1)
render_expected("Two result sets: MEVO_FINANCE sees US and Canada with gross margin; MEVO_SUPPLY_CHAIN sees Canada only with gross margin NULL.")
render_troubleshoot([
    ("Both roles see the same data", "Policies must test CURRENT_ROLE(), not IS_ROLE_IN_SESSION(). Ask CoCo to recreate them that way."),
])

render_explanation("What you should see", """
| Role | Regions visible | Gross margin |
|------|-----------------|--------------|
| MEVO_FINANCE | US + Canada | Visible |
| MEVO_SUPPLY_CHAIN | Canada only | NULL (masked) |

The policies live on the **tables**, so the semantic view, agent, CoWork, dashboards and Teams all enforce them with no extra work.
For security teams, that's how access is enforced globally: one policy, every surface.

:material/science: `EXECUTE USING POLICY_CONTEXT` lets you test policies as another role without switching sessions, which is a handy habit for policy reviews.
""")

st.markdown("---")
render_step(2, "Same question, two roles: see the redacted answer", 5)
with st.container(border=True):
    st.markdown("""##### :material/shield: The governance moment
In **CoWork**, choose **Mevotech Fill Rate Assistant** and ask this question **twice**: first with your role set to `MEVO_FINANCE`, then switch your role (top-left user menu) to `MEVO_SUPPLY_CHAIN` and start a new conversation.
""")
    st.code("What is our gross margin % and fill rate by region for 2026, and which customers have the biggest penalty exposure?", language="text", wrap_lines=True)
    st.markdown("""
| | MEVO_FINANCE | MEVO_SUPPLY_CHAIN |
|---|---|---|
| **Regions** | US and Canada | Canada only (row access) |
| **Gross margin %** | Real values | Masked: the agent says margin isn't available to this role |
| **Customers listed** | All contracted customers | Canadian customers only |

Same agent, same semantic view, same question. The **data** decides what each person sees, not the prompt.
""")

render_step(3, "Ask CoWork as Finance and Supply Chain", 10)
with st.container(border=True):
    st.markdown("""
In Snowsight, open **CoWork** from the left navigation and start a new conversation. Choose **Mevotech Fill Rate Assistant**
(`MEVO_FILL_RATE_AGENT`) in the agent picker. If your account uses a CoWork profile, an admin adds the agent to the profile in **CoWork Admin**.

**Role-play each persona.** Ask the Finance questions, then the Supply Chain ones. To see governance in action, switch your active
role to `MEVO_SUPPLY_CHAIN` and ask the margin question again.
""")

st.markdown("#### :material/chat: Questions to ask CoWork")
st.caption("Copy and paste each question into CoWork one at a time. Follow-ups build on the conversation.")

questions = [
    ("Finance: Daily pulse", "What's our fill rate and total sales month to date versus the 94% target? Show it as a chart against the same month last year."),
    ("Finance: Penalty exposure", "Which contracted customers are below their contract target this month, and what is our total penalty exposure? Rank them."),
    ("Finance: Margin leakage", "What was our lost sales value from short shipments this quarter, by product line, and what is gross margin % for each line?"),
    ("Finance: Contract terms", "For the customer with the highest penalty exposure, what does the contract say about credits and escalation?"),
    ("Supply Chain: Root cause", "Why is fill rate below target over the last 3 months? Break it down by short-ship reason and product line."),
    ("Supply Chain: Expedite list", "Which SKUs are high stock risk right now, which supplier makes them, and what have those suppliers told us about recovery dates?"),
    ("Supply Chain: Customer impact", "Which customers have raised short-ship cases about wheel hub assemblies, and are any of them talking about switching suppliers?"),
    ("Sales: Account review", "Give me a one-page account brief for Keystone Fleet Parts Co.: sales trend, fill rate vs target, open issues from case notes, and what we need to ship next month to get back to 95%."),
]

for title, question in questions:
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.code(question, language="text", wrap_lines=True)

st.space("small")

render_step(4, "Optional: automate a daily red-flag brief", 5)

PROMPT_7_2 = """In MEVO_HOL.GOLD, automate a daily red-flag brief for Finance and Supply Chain:

1. Create a table DAILY_RED_FLAG_BRIEF (BRIEF_DATE DATE, BRIEF_TEXT VARCHAR, CREATED_AT TIMESTAMP).
2. Create a stored procedure GENERATE_RED_FLAG_BRIEF() that gathers: network fill rate MTD vs 94%, contracted customers below target this month with penalty exposure (from CUSTOMER_MONTHLY_FILL), HIGH risk SKUs (from SKU_STOCK_RISK), and alerts from FILL_RATE_ALERTS in the last 7 days if that table exists. Pass that data as JSON to AI_COMPLETE('claude-sonnet-4-6', ...) with instructions to write a concise brief with sections "Red flags", "Penalty exposure", "Stock risks to expedite" and "Recommended actions", using only the data provided. Insert the result into DAILY_RED_FLAG_BRIEF. Use the latest ORDER_DATE as "today".
3. Create a task DAILY_RED_FLAG_BRIEF_TASK on MEVO_WH scheduled with CRON '0 7 * * 1-5 America/Toronto' that calls the procedure. Leave it SUSPENDED.
4. Call the procedure once now and show the brief."""

render_prompt("Prompt 7.2", "Daily Red-Flag Brief (AI + Task)", PROMPT_7_2)
render_expected("A brief dated December 15, 2026 with MTD fill rate around 91% vs 94%, about $20K penalty exposure across 5 customers, and the Pune hub-assembly SKUs to expedite. The procedure takes about 30 seconds.")
render_troubleshoot([
    ("*INTO clause is not allowed*", "Ask: *Use scalar assignments like d := (SELECT ...) instead of SELECT INTO.*"),
    ("Brief invents numbers", "Ask CoCo to tighten the instruction: *use only the JSON provided; say 'no data' when a section is empty.*"),
])

render_explanation("Taking it further", """
- Send the brief by email with `SYSTEM$SEND_EMAIL` and a notification integration, or post it to a Teams channel.
- Surface the same agent inside **Microsoft Teams and M365 Copilot** with the Snowflake Cortex Agents app (see Showcase).
  Users stay in the Microsoft tools they already use, and the data and governance stay in Snowflake.
""")

render_check("""Check Session 7, change nothing: SHOW MASKING POLICIES and ROW ACCESS POLICIES in MEVO_HOL.ANALYTICS, confirm MASK_COST_MARGIN is on GOLD.FACT_ORDER_LINE_FILL and RAP_CUSTOMER_REGION is on GOLD.CUSTOMER_MONTHLY_FILL, and confirm roles MEVO_FINANCE and MEVO_SUPPLY_CHAIN exist. PASS or FAIL for each.""")

render_presenter("""
**Timing:** budget 30 min: about 12 min of slides (CoWork and governance), then hands-on: Step 1 (10), the two-role moment (5), then 4 of the 8 questions. Step 4 is for fast finishers.

**Watch out:** after this session, the row access policy also hides rows from some background jobs (for example the ML forecast trainer). Prompt 5.4 builds from Silver for the same reason.
""")

render_key_concepts([
    {"term": "Runs as the user", "definition": "CoWork and agents execute with the asking user's role, so masking and row access policies apply to every answer."},
    {"term": "Profiles control routing, not access", "definition": "A CoWork profile decides which agents a group can reach. Grants and policies still decide what data they see."},
    {"term": "Verified, traceable answers", "definition": "CoWork shows the SQL and source documents behind each answer, which is what makes it safe to use instead of an ad-hoc HTML dashboard."},
])

render_what_you_built([
    "MEVO_FINANCE and MEVO_SUPPLY_CHAIN roles with least-privilege grants",
    "Cost/margin masking and region row access, proven side by side",
    "The same CoWork question answered and redacted per role",
    "Persona-based CoWork walkthroughs on MEVO_FILL_RATE_AGENT",
    "Optional: GENERATE_RED_FLAG_BRIEF procedure + weekday 7 AM task (suspended)",
])
