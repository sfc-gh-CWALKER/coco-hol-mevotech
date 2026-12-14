import streamlit as st
from components import render_prompt, render_explanation, render_expected, render_troubleshoot, render_check, render_catch_up, render_presenter, render_whats_happening, render_step

PLUGIN_DIR = ".cortex/plugins/mevotech-bi"

QS = {
    "skill": ("Build Your First CoCo Skill", "https://www.snowflake.com/en/developers/guides/build-a-coco-skill/"),
    "desktop": ("Get Started with CoCo Desktop", "https://www.snowflake.com/en/developers/guides/getting-started-with-coco-desktop/"),
    "ingest": ("Data Ingestion, Transformation & Delivery with CoCo", "https://www.snowflake.com/en/developers/guides/data-ingestion-transformation-delivery-coco/"),
    "agents": ("Building AI Agents with CoCo and CoWork", "https://www.snowflake.com/en/developers/guides/building-ai-agents-with-cortex-code-and-cowork/"),
    "sv": ("Getting Started with Semantic Views", "https://www.snowflake.com/en/developers/guides/getting-started-with-semantic-views/"),
    "zero": ("From Zero to Agents", "https://www.snowflake.com/en/developers/guides/from-zero-to-agents/"),
    "supply": ("Supply Chain Assistant with CoWork", "https://www.snowflake.com/en/developers/guides/supply-chain-assistant-with-cowork/"),
    "rag": ("Building AI Apps: RAG, Text-to-SQL & CoCo", "https://www.snowflake.com/en/developers/guides/accelerate-app-dev-coco/"),
}


def based_on(*keys):
    links = " · ".join(f"[{QS[k][0]}]({QS[k][1]})" for k in keys)
    st.caption(f":material/menu_book: Based on the quickstart: {links}")


def why(text):
    st.markdown(f":material/help: **Why this step:** {text}")


st.title("Lab 1: Build the Fill-Rate Assistant")
c1, c2 = st.columns(2)
c1.markdown(":material/schedule: **10:30 AM to 12:00 PM** (90 min hands-on)")
c2.markdown(":material/construction: **Building:** a team CoCo setup, Gold fill-rate tables, a semantic view, a search service, an agent and a governed CoWork experience")

st.info("""**The story for the morning.** Finance and Supply Chain can't self-serve fill rate today, and the *why* behind a short shipment sits in contracts and case notes.
In 90 minutes the BI team builds one governed assistant that answers *what happened* (semantic view), *why* (search over documents) and *what can we do* (agent), and that shows each role only what it's allowed to see.
This afternoon (Lab 2) you add a **next-quarter forecast** to the same data and plug it into this assistant.""")

st.markdown("""
| # | Step | Time | Quickstart it's based on |
|---|---|---|---|
| 0 | Connect and load the lab data | 10 min | Get Started with CoCo Desktop |
| 1 | Team setup: AGENTS.md and the standards skill | 12 min | Build Your First CoCo Skill |
| 2 | Package it as a plugin with a safety hook | 8 min | Build Your First CoCo Skill |
| 3 | Build the Gold fill-rate tables with the skill | 10 min | Data Ingestion, Transformation & Delivery |
| 4 | Create and test the semantic view | 20 min | Getting Started with Semantic Views; Building AI Agents |
| 5 | Search over contracts and case notes | 8 min | Supply Chain Assistant; RAG & Text-to-SQL |
| 6 | Build and test the agent | 12 min | Building AI Agents with CoCo and CoWork |
| 7 | Governance: same question, two roles, in CoWork | 10 min | From Zero to Agents |
| | **Total** | **90 min** | Stretch goals at the bottom for fast finishers |
""")

render_presenter("""
**Run of show:** keep each step to its time box. Demo the first prompt of each step on screen, then let the room run it.
If more than a third of the room is behind at the end of a step, have them use the **Catch me up** prompt and move on together.

**Checkpoints to say out loud:** 10:40 data loaded · 11:00 Gold built · 11:20 semantic view answers questions · 11:40 agent answers *why* · 11:55 redacted answer in CoWork.
""")

# ---------------------------------------------------------------- Step 0
st.markdown("---")
render_step(0, "Connect and load the lab data", 10)
based_on("desktop")
why("Everyone starts from the same data, so nobody's lab depends on a file upload working on their laptop. The raw ERP and Salesforce extracts land in **Bronze** exactly as they arrive, and **Silver** cleans them (types, de-duplication, SKU fixes).")

render_prompt("Prompt L1.0a", "Check Your Connection", """Tell me which Snowflake account, user, role and warehouse I'm connected to, list the databases I can see, and tell me what you can do for a BI team in a few bullet points. Don't create anything.""")

render_prompt("Prompt L1.0b", "Load Bronze and Silver", """Set up the Mevotech lab data:

1. Create database MEVO_HOL with schemas BRONZE, SILVER, GOLD and ANALYTICS, an internal stage MEVO_HOL.BRONZE.DATA with a directory table, and a SMALL warehouse MEVO_WH (AUTO_SUSPEND = 60, AUTO_RESUME = TRUE).
2. Upload the 12 CSV files in ~/Downloads/mevotech_fill_rate_data/ to @MEVO_HOL.BRONZE.DATA with PUT (AUTO_COMPRESS = FALSE, OVERWRITE = TRUE), create a CSV file format with PARSE_HEADER = TRUE, and for each file create a Bronze table of the same name with INFER_SCHEMA and COPY INTO it. Do not clean anything in Bronze.
3. Build Silver in MEVO_HOL.SILVER: DIM_CUSTOMER (with REGION 'US' or 'Canada'), DIM_SUPPLIER, DIM_WAREHOUSE, DIM_PRODUCT (with supplier name, country and lead time), ORDER_LINES (latest LOAD_TS per LINE_ID, UPPER(TRIM(SKU)), ORDER_DATE, CUSTOMER_ID, WAREHOUSE_ID, ORDER_TYPE, IS_OPEN when SHIPPED_QTY is NULL), INVENTORY_WEEKLY, PURCHASE_ORDERS and FORECAST_MONTHLY.

Show row counts per table when done.""")
render_expected("12 Bronze tables (about 4,460 order lines) and 8 Silver tables, with ORDER_LINES at about 4,420 rows after de-duplication.")
render_explanation("What's in the data", """
- **ERP (QUANTUM_ERP):** sales orders and lines, product master (40 SKUs across Control Arms, Ball Joints, Tie Rods, Stabilizer Links, Wheel Hub Assemblies, TTX Brake Pads), inventory snapshots, purchase orders, and the planners' Excel demand forecast.
- **Salesforce:** customer master with contract fill-rate targets and penalty rates.
- **Documents:** customer contracts, short-ship case notes and supplier delay reports.
- **Deliberate data problems** for Silver to fix: duplicate line loads, lower-case and padded SKUs, and open lines with no shipped quantity.
""")
render_troubleshoot([
    ("PUT not supported", "You're in CoCo in Snowsight. Upload the CSVs through **Catalog, Stage, + Files**, then rerun the prompt and say the files are already on the stage."),
    ("Files not found", "Download and unzip the lab data from the Getting Started page into ~/Downloads/mevotech_fill_rate_data/."),
])

# ---------------------------------------------------------------- Step 1
st.markdown("---")
render_step(1, "Team setup: AGENTS.md and the standards skill", 12)
based_on("skill")
why("Gurvinder asked for *skills for the BI team*. AGENTS.md holds the facts CoCo should always know about Mevotech. A **skill** is a reusable recipe: write the team's standards once, and every build follows them, whoever runs it.")

render_prompt("Prompt L1.1a", "Create AGENTS.md", """Create an AGENTS.md file at the root of this folder for the Mevotech BI team. Include:
- Snowflake database MEVO_HOL with schemas BRONZE (raw), SILVER (cleaned), GOLD (business-ready) and ANALYTICS (semantic view, search, agent); warehouse MEVO_WH
- Bronze is never cleaned in place; Silver and Gold are tables rebuilt from the layer below
- Fill rate is always SUM(SHIPPED_QTY)/SUM(ORDERED_QTY) on shipped lines; company target 94%
- "Today" for reporting is MAX(ORDER_DATE) in the data
- Save every DDL statement you run to the sql/ folder, one file per object
Keep it short.""")

render_prompt("Prompt L1.1b", "Create the mevotech-bi-standards Skill", f"""Create a skill at {PLUGIN_DIR}/skills/mevotech-bi-standards/SKILL.md with YAML frontmatter (name: mevotech-bi-standards, and a one-sentence description telling CoCo to use it whenever we build or change a Snowflake database, schema, warehouse, table, view, semantic view or agent for Mevotech BI).

# Conventions
1. Naming: UPPER_SNAKE_CASE; DIM_<entity>, FACT_<process>, aggregates <ENTITY>_<GRAIN>_<SUBJECT> (e.g. CUSTOMER_MONTHLY_FILL); booleans start IS_ or HAS_; quantities end _QTY, money ends _VALUE, _REVENUE or _COST.
2. Silver and Gold are CREATE OR REPLACE TABLE ... AS SELECT from the layer below; never SELECT *.
3. Every schema, table and metric column gets a COMMENT in business language.
4. Warehouses are XSMALL or SMALL with AUTO_SUSPEND = 60 and AUTO_RESUME = TRUE.

# Workflow
1. State the layer and the object name before writing SQL.
2. Write the SQL, save it to sql/, and execute it.
3. Report a checklist: naming, comments, warehouse settings, no SELECT *.

Keep it concise: no examples, no error handling. Don't use the cortex CLI; write the file directly.""")
render_expected("AGENTS.md at the folder root and SKILL.md under .cortex/plugins/mevotech-bi/skills/. Type **$** in the CoCo chat and the skill appears in the list.")
render_explanation("AGENTS.md vs a skill", """
| | AGENTS.md | Skill |
|---|---|---|
| Loaded | In every chat, always | Only when the task matches (or you type `$skill-name`) |
| Holds | Facts: names, KPIs, rules | A procedure: steps, checklists, standards |
| Best for | "What we always know" | "How we always do it" |

The quickstart also shows the built-in **skill-development** skill, which interviews you and writes the skill for you. Try it later with *"help me write a skill for …"*.
""")

# ---------------------------------------------------------------- Step 2
st.markdown("---")
render_step(2, "Package it as a plugin with a safety hook", 8)
based_on("skill")
why("A **plugin** bundles skills, hooks and agents into one versioned package the whole team installs. The **hook** is a guard-rail that runs before every tool call. Here it blocks DROP DATABASE and DROP SCHEMA, whatever the prompt says.")

render_prompt("Prompt L1.2", "Create the Plugin and Hook", f"""Turn this into a CoCo plugin. Write the files directly; don't use the cortex CLI or a terminal.

1. {PLUGIN_DIR}/.cortex-plugin/plugin.json with: name "mevotech-bi", description "Mevotech BI standards: a build skill and a drop-protection hook", version "1.0.0", author me, skills "./skills", hooks "./hooks/hooks.json".
2. A PreToolUse hook. Check the CoCo Desktop hooks docs (https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-desktop/hooks) for the format. Create {PLUGIN_DIR}/hooks/block-drops.sh that reads the hook JSON from stdin and, if the text contains DROP DATABASE or DROP SCHEMA (any case), writes "Dropping databases or schemas is not allowed from CoCo. Ask a Snowflake admin." to stderr and exits 2. Otherwise exit 0. Create {PLUGIN_DIR}/hooks/hooks.json that runs it on PreToolUse with matcher ".*".

Then tell me to turn the plugin on in Settings, Plugins.""")
render_expected("After you switch the plugin on, asking CoCo to *drop schema MEVO_HOL.GOLD* is blocked with the hook's message.")
render_whats_happening("Prove the hook works: ask CoCo **Drop schema MEVO_HOL.BRONZE**. It should refuse with the hook's message. Nothing is dropped.")

# ---------------------------------------------------------------- Step 3
st.markdown("---")
render_step(3, "Build the Gold fill-rate tables with the skill", 10)
based_on("ingest")
why("This is where the skill earns its keep. The prompt only describes the business logic: the skill adds the naming, comments and saved DDL. **Gold** is what the semantic view, agent, notebook and dashboards all read.")

render_prompt("Prompt L1.3", "Build the Gold Layer (Fill-Rate Marts)", """$mevotech-bi-standards Build the Gold layer in MEVO_HOL.GOLD from MEVO_HOL.SILVER. Use the latest ORDER_DATE in the data as "today".

1. FACT_ORDER_LINE_FILL: one row per shipped order line (IS_OPEN = FALSE) joined to DIM_PRODUCT for UNIT_COST. Columns: LINE_ID, ORDER_ID, ORDER_DATE, ORDER_MONTH, CUSTOMER_ID, SKU, WAREHOUSE_ID, ORDER_TYPE, ORDERED_QTY, SHIPPED_QTY, SHORT_QTY, LINE_FILL_RATE, UNIT_PRICE, UNIT_COST, ORDERED_VALUE, SHIPPED_REVENUE, SHORT_VALUE, GROSS_MARGIN (shipped x (price - cost)), IS_SAME_DAY_SHIP, IS_FULL_SHIP, SHORT_SHIP_REASON.
2. CUSTOMER_MONTHLY_FILL: per CUSTOMER_ID and ORDER_MONTH: TOTAL_ORDERED_QTY, TOTAL_SHIPPED_QTY, TOTAL_SHIPPED_VALUE, FILL_RATE, CONTRACT_FILL_RATE_TARGET, IS_CONTRACTED, PENALTY_RATE_PCT, IS_BELOW_TARGET, UNITS_BELOW_TARGET = GREATEST(0, CEIL(target x ordered) - shipped), and PENALTY_EXPOSURE = TOTAL_SHIPPED_VALUE x PENALTY_RATE_PCT when contracted AND below target, else 0.
3. SKU_STOCK_RISK: per SKU from the latest INVENTORY_WEEKLY snapshot: AVAILABLE_QTY, AVG_WEEKLY_DEMAND (last 8 weeks of orders / 8), WEEKS_OF_COVER, OPEN_PO_QTY and NEXT_PROMISED_DATE from open POs, FILL_RATE_LAST_8_WEEKS, supplier name and country, and RISK_TIER: HIGH if cover < 2 weeks or recent fill < 85%, MEDIUM if < 4 weeks or < 92%, else LOW.

Then show network fill rate by month for 2026 and the 5 customers furthest below target in the latest full month.""")
render_expected("3 Gold tables with COMMENTs on every column, DDL saved under sql/, and fill rate sliding below 94% from August 2026.")
render_explanation("Medallion in one sentence", "Bronze is *what arrived*, Silver is *what's true*, Gold is *what the business asks about*. The names don't matter; keeping raw, clean and business-ready data separate does, so you can always rebuild and audit.")

# ---------------------------------------------------------------- Step 4
st.markdown("---")
render_step(4, "Create and test the semantic view", 20)
based_on("sv", "agents")
why("Gurvinder asked for *semantic views in more depth*. A semantic view defines fill rate, penalty exposure, MTD and YTD **once**, in business language, so the agent, CoWork, dashboards and BI tools all give the same answer. Synonyms, instructions and verified queries are what make it accurate.")

render_prompt("Prompt L1.4a", "Create the Semantic View", """/semantic_studio In MEVO_HOL.ANALYTICS, create a semantic view called MEVO_FILL_RATE_SV for use with Cortex Analyst. It should cover these tables: MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL, MEVO_HOL.GOLD.CUSTOMER_MONTHLY_FILL, MEVO_HOL.SILVER.DIM_CUSTOMER, MEVO_HOL.SILVER.DIM_PRODUCT, MEVO_HOL.SILVER.DIM_WAREHOUSE.

Include:
- Relationships (do NOT specify join_type; left_table = fact/many side, right_table = dimension; primary keys DIM_CUSTOMER.CUSTOMER_ID, DIM_PRODUCT.SKU, DIM_WAREHOUSE.WAREHOUSE_ID): FACT_ORDER_LINE_FILL.CUSTOMER_ID -> DIM_CUSTOMER, FACT_ORDER_LINE_FILL.SKU -> DIM_PRODUCT, FACT_ORDER_LINE_FILL.WAREHOUSE_ID -> DIM_WAREHOUSE, CUSTOMER_MONTHLY_FILL.CUSTOMER_ID -> DIM_CUSTOMER
- Facts: ORDERED_QTY, SHIPPED_QTY, SHORT_QTY, ORDERED_VALUE, SHIPPED_REVENUE, SHORT_VALUE, GROSS_MARGIN, UNIT_PRICE, UNIT_COST, PENALTY_EXPOSURE, UNITS_BELOW_TARGET
- Dimensions: ORDER_DATE, ORDER_MONTH, ORDER_TYPE, SHORT_SHIP_REASON, IS_SAME_DAY_SHIP, CUSTOMER_NAME, CHANNEL, COUNTRY, REGION, IS_CONTRACTED, ACCOUNT_MANAGER, PRODUCT_LINE, BRAND, VEHICLE_SEGMENT, SUPPLIER_NAME, SUPPLIER_COUNTRY, WAREHOUSE_NAME
- Synonyms (fill rate: "fill %", "order fill", "service level"; short-shipped units: "shorts", "backorders"; shipped revenue: "sales", "net sales"; customer: "account", "distributor"; product line: "category")
- Metrics: FILL_RATE = SUM(SHIPPED_QTY)/SUM(ORDERED_QTY); SHORT_SHIPPED_UNITS; TOTAL_SALES = SUM(SHIPPED_REVENUE); GROSS_MARGIN_PCT; SAME_DAY_SHIP_RATE; LOST_SALES_VALUE = SUM(SHORT_VALUE); ORDER_COUNT; TOTAL_PENALTY_EXPOSURE = SUM(PENALTY_EXPOSURE) from CUSTOMER_MONTHLY_FILL; CUSTOMERS_BELOW_TARGET
- An AI_SQL_GENERATION instruction: Mevotech is a build-to-stock aftermarket parts manufacturer. Fill rate = units shipped / units ordered, target 94%; contracted customers have their own CONTRACT_FILL_RATE_TARGET. Always compute fill rate as a ratio of sums. "Today" is MAX(ORDER_DATE), so MTD and YTD are relative to it, not CURRENT_DATE. Penalty exposure only applies to contracted customers. Format fill rate as a percentage with one decimal.

Execute the SQL and confirm with DESCRIBE SEMANTIC VIEW.""")

render_prompt("Prompt L1.4b", "Test with Business Questions", """Ask Cortex Analyst these questions using MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV:

1. What is our fill rate month to date versus the 94% target?
2. Which contracted customers are below their contract target this month, and what is our total penalty exposure?
3. What are the top 5 SKUs by short-shipped units in the last 3 months, and which supplier makes each one?
4. Show total sales and fill rate by product line for 2026 year to date, compared to the same period in 2025.

Show the generated SQL and results for each.""")

render_prompt("Prompt L1.4c", "Add Verified Queries", """Expand MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV with 3 verified queries (questions with their exact SQL) for: "fill rate MTD vs target", "contracted customers below target this month with penalty exposure", and "top short-shipped SKUs by supplier last 3 months". Also add a custom instruction: when a user asks "why" fill rate is low, break it down by SHORT_SHIP_REASON and PRODUCT_LINE. Execute and DESCRIBE it.""")
render_expected("Analyst answers all four questions with the right SQL: fill rate is a ratio of sums, MTD is anchored to December 15, 2026, and Keystone Fleet Parts is below its 95% target.")
render_explanation("Semantic views in more depth (what the team asked for)", """
**The four parts that drive accuracy**

| Part | What it does | Example |
|---|---|---|
| Facts and dimensions | The columns Analyst may use | `SHIPPED_QTY`, `PRODUCT_LINE` |
| Metrics | Business definitions, written once | `FILL_RATE = SUM(SHIPPED)/SUM(ORDERED)` |
| Synonyms and instructions | How people actually talk | "service level" means fill rate; "today" is MAX(ORDER_DATE) |
| Verified queries | Approved answers to key questions | "Fill rate MTD vs target" |

**What semantic views can't do (yet):** they don't replace modelling (dirty Gold gives wrong answers), very large views slow the model down (keep one per domain), and relationships must be many-to-one from fact to dimension.

**Autopilot** (Snowsight, AI & ML, Semantic views) can draft a view from query history. Use it to start, then curate with the parts above.
""")
render_catch_up("""Catch me up on Step 4: create semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV over GOLD.FACT_ORDER_LINE_FILL, GOLD.CUSTOMER_MONTHLY_FILL and SILVER.DIM_CUSTOMER, DIM_PRODUCT, DIM_WAREHOUSE, with primary keys on the dimensions, no join_type, and metrics FILL_RATE = SUM(SHIPPED_QTY)/SUM(ORDERED_QTY), TOTAL_SALES = SUM(SHIPPED_REVENUE), TOTAL_PENALTY_EXPOSURE = SUM(PENALTY_EXPOSURE). "Today" is MAX(ORDER_DATE). Create it and DESCRIBE it.""")

# ---------------------------------------------------------------- Step 5
st.markdown("---")
render_step(5, "Search over contracts and case notes", 8)
based_on("supply", "rag")
why("Numbers tell you *what* happened. The *why*, like a shipment held at port or a contract penalty clause, lives in documents. Cortex Search indexes them so the agent can quote them.")

render_prompt("Prompt L1.5", "Create the Cortex Search Service", """In MEVO_HOL.ANALYTICS:

1. Create a table MEVO_KNOWLEDGE_BASE (DOC_ID, DOC_TYPE, CONTENT, METADATA_CATEGORY, METADATA_PRIORITY, CUSTOMER_ID, DOC_DATE) that combines BRONZE.CUSTOMER_CONTRACTS (DOC_TYPE 'CONTRACT'), BRONZE.SHORT_SHIP_CASE_NOTES (DOC_TYPE 'CASE_NOTE', CONTENT = 'SKU ' || SKU || ' order ' || ORDER_ID || ': ' || CASE_NOTE) and BRONZE.SUPPLIER_DELAY_REPORTS (DOC_TYPE 'SUPPLIER_REPORT', CONTENT = REPORT_TEXT).
2. Create CORTEX SEARCH SERVICE MEVO_KNOWLEDGE_SEARCH ON content ATTRIBUTES metadata_category, metadata_priority, doc_type, customer_id WAREHOUSE = MEVO_WH TARGET_LAG = '1 hour' EMBEDDING_MODEL = 'snowflake-arctic-embed-l-v2.0' over that table.
3. Test it with SEARCH_PREVIEW: "hub assembly shipment held at port supplier delay", and "fill rate penalty credit below target" filtered to doc_type = 'CONTRACT'. Show the top 3 results for each.""")
render_expected("85 documents indexed. The first search returns Pune Precision Bearings delay reports; the second returns contract penalty clauses.")
render_whats_happening("Indexing takes a minute or two. Use the time to explain hybrid search: keyword plus semantic matching, with filters on attributes like customer and document type.")

# ---------------------------------------------------------------- Step 6
st.markdown("---")
render_step(6, "Build and test the agent", 12)
based_on("agents")
why("One assistant for *what happened*, *why* and *what can we do*. The agent decides which tool to use: the semantic view for numbers and search for documents. Build it once, and CoWork, Teams and other clients all call the same governed object.")

render_prompt("Prompt L1.6a", "Create the Cortex Agent", """In MEVO_HOL.ANALYTICS, create a Cortex Agent called MEVO_FILL_RATE_AGENT with display name "Mevotech Fill Rate Assistant" and orchestration model auto. Tools: Cortex Analyst on MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV (fill rate, sales, short-shipped units, penalty exposure, MTD/YTD), Cortex Search on MEVO_HOL.ANALYTICS.MEVO_KNOWLEDGE_SEARCH (id_column DOC_ID, title_column DOC_TYPE; contract terms, allocation policy, case notes, supplier delay reports), and data_to_chart.

Instructions: Mevotech is a build-to-stock aftermarket steering, suspension and driveline parts manufacturer (brands TTX, Supreme, Original Grade). Fill rate target is 94%; contracted customers have their own target and penalty rate. Always state fill rate vs target. When explaining a low fill rate, check both the numbers (by reason, product line, supplier) and the documents. Lead with the answer in one sentence, then supporting numbers. Flag red items clearly. Include 4 sample questions spanning both tools.

Execute and show confirmation.""")

render_prompt("Prompt L1.6b", "Test the Agent", """Test MEVO_FILL_RATE_AGENT in MEVO_HOL.ANALYTICS:

1. "What is our fill rate month to date, and which 3 customers are furthest below their target?"
2. "Why is Keystone Fleet Parts below target, and what does their contract say happens if this continues?"
3. "Which SKUs are at high stock risk, and what have the suppliers told us about when stock will arrive?"

Show the responses and which tools the agent used for each.""")
render_expected("Question 1 uses Analyst only. Questions 2 and 3 use both tools: Keystone is short on Wheel Hub Assemblies from Pune Precision Bearings, and the contract's penalty credit applies.")
render_explanation("How agent evaluations work (from the quickstart)", "The quickstart also runs **agent evaluations**: a set of questions with expected answers, scored for correctness. That's how you'd prove the agent is ready before giving it to Finance. Add it as a stretch goal or a follow-up session.")

# ---------------------------------------------------------------- Step 7
st.markdown("---")
render_step(7, "Governance: same question, two roles, in CoWork", 10)
based_on("zero")
why("Gurvinder's ask was *CoWork for business users with limited access, while BI controls the data*. Masking and row access policies sit on the tables, so the semantic view, agent and CoWork all respect them automatically. Nobody has to rebuild anything per role.")

render_prompt("Prompt L1.7", "Masking + Row Access by Persona", """In MEVO_HOL, set up governance for two business personas:

1. Create roles MEVO_FINANCE and MEVO_SUPPLY_CHAIN and grant both to my current user. Grant both: USAGE on warehouse MEVO_WH, database MEVO_HOL and schemas SILVER, GOLD, ANALYTICS; SELECT on all tables in SILVER and GOLD; SELECT on semantic view ANALYTICS.MEVO_FILL_RATE_SV; USAGE on search service ANALYTICS.MEVO_KNOWLEDGE_SEARCH and agent ANALYTICS.MEVO_FILL_RATE_AGENT; and database role SNOWFLAKE.CORTEX_USER.
2. Create a masking policy ANALYTICS.MASK_COST_MARGIN (NUMBER) that returns the real value only when CURRENT_ROLE() IN ('ACCOUNTADMIN', 'MEVO_FINANCE') and NULL otherwise. Apply it to UNIT_COST and GROSS_MARGIN in GOLD.FACT_ORDER_LINE_FILL and UNIT_COST in SILVER.DIM_PRODUCT.
3. Create ANALYTICS.REGION_ACCESS (ROLE_NAME, REGION) with ('MEVO_SUPPLY_CHAIN','Canada') and a row access policy ANALYTICS.RAP_CUSTOMER_REGION on CUSTOMER_ID that allows all rows for ACCOUNTADMIN and MEVO_FINANCE, and otherwise only customers whose DIM_CUSTOMER.REGION matches REGION_ACCESS for CURRENT_ROLE(). Apply it to CUSTOMER_ID on GOLD.FACT_ORDER_LINE_FILL and GOLD.CUSTOMER_MONTHLY_FILL.
4. Prove it: run fill rate, total sales and gross margin by REGION for 2026 using EXECUTE USING POLICY_CONTEXT(CURRENT_ROLE => 'MEVO_FINANCE') and then 'MEVO_SUPPLY_CHAIN', and show both results side by side.

Execute all SQL.""")
render_expected("Finance sees US and Canada with gross margin. Supply Chain sees Canada only, with gross margin blank.")

with st.container(border=True):
    st.markdown("""**The redacted-answer moment (in CoWork)**
1. Open **CoWork** (ai.snowflake.com, or AI & ML, then CoWork) and choose **Mevotech Fill Rate Assistant**.
2. Switch role to **MEVO_FINANCE** and ask: *"What were total sales, gross margin and fill rate by region for 2026?"*
3. Switch to **MEVO_SUPPLY_CHAIN** and ask the **same question**.
4. Compare: same agent, same question, a different answer. Supply Chain gets Canada only and no margin.""")
render_explanation("Why this is the right pattern", "Policies live on the data, not in the app. One agent serves every role, and audit is one place (ACCOUNT_USAGE.POLICY_REFERENCES). That's what lets BI hand CoWork to the business without giving up control.")

# ---------------------------------------------------------------- Stretch
st.markdown("---")
st.markdown("### :material/rocket_launch: Stretch goals (fast finishers)")
with st.expander("Add stock risk to the semantic view"):
    st.code("""Expand MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV: add MEVO_HOL.GOLD.SKU_STOCK_RISK with a relationship SKU_STOCK_RISK.SKU -> DIM_PRODUCT.SKU, dimensions RISK_TIER and NEXT_PROMISED_DATE, facts WEEKS_OF_COVER, AVAILABLE_QTY and OPEN_PO_QTY, and a metric HIGH_RISK_SKU_COUNT. Then ask: "Which high-risk SKUs are from Indian suppliers and how many units did they short-ship last month?\"""", language="text", wrap_lines=True)
with st.expander("Add a read-only standards reviewer (subagent)"):
    st.code(f"""Check the CoCo Desktop agents docs (https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-desktop/agents) for the format, then create a subagent at {PLUGIN_DIR}/agents/bi-standards-review.md that reviews every .sql file in sql/ against the mevotech-bi-standards skill and returns a PASS/FAIL table per file. It never edits files; give it only read, grep and glob. Then run it on sql/.""", language="text", wrap_lines=True)
with st.expander("Ask the agent in CoWork from your phone, or schedule a daily brief"):
    st.markdown("Open CoWork on mobile and ask a question, or see the **Session 7** reference module for the daily red-flag brief (AI_COMPLETE + task).")

render_check("""Check Lab 1, change nothing: confirm tables in MEVO_HOL.GOLD (FACT_ORDER_LINE_FILL, CUSTOMER_MONTHLY_FILL, SKU_STOCK_RISK), semantic view ANALYTICS.MEVO_FILL_RATE_SV, search service ANALYTICS.MEVO_KNOWLEDGE_SEARCH (ACTIVE), agent ANALYTICS.MEVO_FILL_RATE_AGENT, masking policy ANALYTICS.MASK_COST_MARGIN and row access policy ANALYTICS.RAP_CUSTOMER_REGION, and roles MEVO_FINANCE and MEVO_SUPPLY_CHAIN. PASS or FAIL for each.""")

st.success(""":material/arrow_forward: **Hand-off to Lab 2 (2:00 PM):** you now have governed Gold data, a semantic view and an agent. After Michelle's session you'll forecast next quarter's sales on the **same Gold and Silver tables**, test the model against the planners' Excel forecast, and then **ask this agent about the forecast**.""")
