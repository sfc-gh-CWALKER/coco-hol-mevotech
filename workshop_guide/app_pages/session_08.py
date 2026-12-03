import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_presenter

render_session_header(8, "Skills & Plugins for the BI Team", "3:05 PM", "35 min", "A custom mevotech-bi-standards skill, the MEVO_MCP server, and an account health-check workflow")

render_technologies_used([
    {"name": "CoCo Skills", "description": "Markdown files (SKILL.md) that teach Cortex Code your team's standards and workflows. Invoke one with $skill-name. It's shared between CoCo Desktop and CLI, and can be shared to Snowsight through Horizon Catalog.", "icon": "extension"},
    {"name": "Bundled skills", "description": "Skills that ship with CoCo for semantic views, dynamic tables, cost and security reviews and more. Run /skill list to see them.", "icon": "inventory_2"},
    {"name": "Snowflake-managed MCP Server", "description": "Exposes your agent, search service or semantic view to any MCP client (IDEs, other AI assistants) with Snowflake OAuth or External OAuth and RBAC.", "icon": "hub"},
])

st.info("""
:material/groups: **This session is for the BI developers, not end users.** A skill is how a small team scales: write your
conventions down once, and every CoCo session follows them, whether it's a new hire, a consulting partner, or you in six months.
""")

render_split(
    you=["Use CoCo Desktop for Step 1", "Paste 3 prompts", "Compare your result with a teammate's"],
    coco=["Writes the mevotech-bi-standards skill", "Follows it to build a new Gold mart", "Exposes the agent through an MCP server"],
)
render_new_chat()

render_step(1, "Write the team skill (CoCo Desktop)", 8)
render_whats_happening("A skill is a Markdown file of your team's rules. Write it once, and CoCo follows it every time without being reminded.")

PROMPT_8_1 = """Create a Cortex Code skill for the Mevotech BI team.

Create the file ~/.snowflake/cortex/skills/mevotech-bi-standards/SKILL.md with YAML frontmatter (name: mevotech-bi-standards, description: Mevotech BI team standards for building Snowflake pipelines, marts, semantic views and agents) and these sections:

# When to Use
Any time we build or review Snowflake objects for Mevotech BI: tables, dynamic tables, views, semantic views, agents, notebooks.

# Standards
- Layers: BRONZE = raw as-landed (never cleaned in place, keep RECORD_SOURCE and LOAD_TS); SILVER = typed, trimmed, de-duplicated (latest LOAD_TS per business key), conformed keys; GOLD = business-ready facts (FACT_*) and aggregates; ANALYTICS = semantic views, search services, agents.
- Naming: UPPER_SNAKE_CASE; dimensions DIM_<entity>; facts FACT_<process>; aggregates <ENTITY>_<GRAIN>_<SUBJECT> (e.g. CUSTOMER_MONTHLY_FILL); booleans start with IS_ or HAS_; quantities end _QTY, money ends _VALUE / _REVENUE / _COST.
- Dynamic tables: Silver uses TARGET_LAG = DOWNSTREAM; Gold uses '1 hour' unless the business asks for fresher; always WAREHOUSE = MEVO_WH; never SELECT *.
- Every table and every metric column gets a COMMENT in business language.
- Fill rate is ALWAYS SUM(SHIPPED_QTY)/SUM(ORDERED_QTY) on shipped (not open) lines. Never average line fill rates. Company target 94%; contracted customers use CONTRACT_FILL_RATE_TARGET.
- "Today" for reporting = MAX(ORDER_DATE) in the data unless told otherwise.
- Any table exposing UNIT_COST or GROSS_MARGIN must have ANALYTICS.MASK_COST_MARGIN applied; any customer-level Gold table must have ANALYTICS.RAP_CUSTOMER_REGION applied.
- Cost guardrails: new warehouses XSMALL or SMALL with AUTO_SUSPEND = 60; suspend tasks created for demos.

# Instructions
1. Before writing SQL, state which layer the object belongs in and its name per the standards.
2. Generate the SQL, execute it, then run a checklist: naming, comments, target lag, policies applied, no SELECT *.
3. Report any standard you could not meet and why.

Then run /skill list (or check the skills directory) and confirm the skill is available."""

render_prompt("Prompt 8.1", "Create the mevotech-bi-standards Skill", PROMPT_8_1)
render_expected("A new file ~/.snowflake/cortex/skills/mevotech-bi-standards/SKILL.md. Type `$` in the chat box and **mevotech-bi-standards** appears in the list.")
render_troubleshoot([
    ("The skill isn't listed", "Check the path is exactly ~/.snowflake/cortex/skills/mevotech-bi-standards/SKILL.md, then start a new chat."),
    ("You're in Snowsight", "Snowsight can't write files to your laptop. Do this step in CoCo Desktop, or watch a neighbour's screen."),
])

render_explanation("Why this matters", """
Your Data Vault and BI conventions currently live in people's heads. A skill puts them **in the tool**:

- Skills in `~/.snowflake/cortex/skills/` are available to you in CoCo Desktop and CLI
- Skills in a repo's `.cortex/skills/` folder are shared with everyone who clones the repo (the team standard)
- Skills shared through **Horizon Catalog** are also available in CoCo in Snowsight

Try `/skill list` to see the bundled skills too (semantic views, dynamic tables, cost and security reviews, and more).
""")

render_step(2, "Use the skill to build a new mart", 10)
render_whats_happening("Notice the prompt says nothing about naming, lag or comments. The skill supplies those.")

PROMPT_8_2 = """$mevotech-bi-standards Build a Gold dynamic table for supplier on-time delivery performance by month, using MEVO_HOL.SILVER.PURCHASE_ORDERS and DIM_SUPPLIER: POs due, POs received on time, on-time %, average days late, and units still outstanding. Then add it to MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV with a relationship to a supplier dimension and an ON_TIME_DELIVERY_PCT metric, and run the standards checklist."""

render_prompt("Prompt 8.2", "Use the Skill to Build a New Mart", PROMPT_8_2)
render_expected("GOLD.SUPPLIER_MONTHLY_DELIVERY (or similar) with TARGET_LAG '1 hour', MEVO_WH and comments, plus a checklist at the end.")

render_explanation("What to look for", """
Without being told again, CoCo should:
- name the table per your convention (for example `GOLD.SUPPLIER_MONTHLY_DELIVERY`)
- use `TARGET_LAG = '1 hour'` and `MEVO_WH`
- add table and column comments
- run the checklist at the end and report any gaps

Ask a teammate to run the same prompt and compare. You should get the same structure from both, which is the point of a shared standard.
""")

render_step(3, "Expose the agent through MCP", 6)

PROMPT_8_3 = """In MEVO_HOL.ANALYTICS, create a Snowflake-managed MCP server called MEVO_MCP that exposes:
- MEVO_FILL_RATE_AGENT as a CORTEX_AGENT_RUN tool named "mevotech-fill-rate-agent" (description: governed answers on Mevotech fill rate, sales, penalty exposure, stock risk, contracts and case notes)
- MEVO_KNOWLEDGE_SEARCH as a CORTEX_SEARCH_SERVICE_QUERY tool named "mevotech-knowledge-search"

Grant USAGE on the MCP server to MEVO_FINANCE and MEVO_SUPPLY_CHAIN. Then DESCRIBE MCP SERVER MEVO_MCP and show me the MCP server URL for my account (use the org-account hostname with hyphens instead of underscores), and explain how I would connect an MCP client to it using OAuth."""

render_prompt("Prompt 8.3", "Expose the Agent through an MCP Server", PROMPT_8_3)
render_expected("MCP server MEVO_MCP created with 2 tools, USAGE granted to both roles, and a URL ending in /mcp-servers/mevo_mcp.")

render_explanation("What this prompt does", """
MCP (Model Context Protocol) is the open standard AI tools use to call external tools. With a **Snowflake-managed MCP server**:

- any MCP-capable client (IDEs, AI assistants, your own apps) can call the **same governed agent**
- authentication is Snowflake OAuth by default, with optional **External OAuth (Entra ID)**
- RBAC decides who can list and call each tool, and every call runs with the caller's role

That's the same OAuth and identity story Mevotech's cyber security team asked about, applied to AI.
""")

st.markdown("---")
st.markdown("#### :material/health_and_safety: Live demo (Snowflake-led): \"CoCo, check the health of my account\"")
with st.container(border=True):
    st.markdown("""
Carson walks through how CoCo turns an account review into a conversation, covering the categories a Snowflake Proactive Health Check looks at:

| Area | Typical finding | What CoCo can do |
|------|-----------------|------------------|
| Performance | Warehouses eligible for **Gen2** | Generate and explain the `ALTER WAREHOUSE ... RESOURCE_CONSTRAINT` statements |
| Cost | Oversized or idle warehouses | Show usage evidence and right-sizing SQL |
| Cost | Missing **resource monitors / account budget** | Draft budgets and monitors with alert thresholds |
| Security | **Inactive users**, system roles granted directly to users | List users, draft disable and revoke scripts for review |
| Security | **Trust Center** findings (strong authentication / MFA) | Explain the Strong Authentication Hub steps and service-user migration |

**Take-home prompt** (run in production with a read-only role; review before executing anything):
```text
Review this Snowflake account's last 30 days: warehouse sizing and Gen2 eligibility, auto-suspend settings,
resource monitors and budgets, inactive users, users with ACCOUNTADMIN/SECURITYADMIN, and Trust Center findings.
Produce a prioritized list with evidence and the exact SQL for each fix. Do NOT execute any changes.
```
""")

render_check("""Check Session 8, change nothing: confirm the mevotech-bi-standards skill file exists, GOLD.SUPPLIER_MONTHLY_DELIVERY (or the table you built) exists, and SHOW MCP SERVERS IN MEVO_HOL.ANALYTICS lists MEVO_MCP. PASS or FAIL for each.""")

render_presenter("""
**Timing:** budget 35 min including the 10-minute health-check demo. Do the demo while Step 2 runs.

**The line to land:** \"CoCo knows Snowflake. It doesn't know *your* rules. A skill teaches it your rules once.\"
""")

render_key_concepts([
    {"term": "Skill scopes", "definition": "Project (.cortex/skills/), user/global (~/.snowflake/cortex/skills/), or shared through Horizon Catalog for Snowsight. Higher-priority locations override lower ones."},
    {"term": "Invoke with $", "definition": "Type $skill-name to load a skill into the conversation. /skill list shows what's available."},
    {"term": "MCP tools", "definition": "Agent, Analyst, Search, SQL and custom UDF tools can all be exposed. The recommended pattern is to expose the agent as the single governed interface."},
])

render_what_you_built([
    "mevotech-bi-standards skill encoding your layer, naming, fill-rate and governance rules",
    "A new Gold mart and semantic view metric built to standard by the skill",
    "MEVO_MCP server exposing the agent and search with RBAC",
    "A take-home health-check prompt for the production account",
])
