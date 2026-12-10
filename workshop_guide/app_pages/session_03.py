import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_catch_up, render_presenter

render_session_header(3, "Semantic Views, Ontology & Cortex Sense", "11:00 AM", "45 min", "MEVO_FILL_RATE_SV: governed business definitions of fill rate, penalty exposure and sales")

render_technologies_used([
    {"name": "Semantic View", "description": "A first-class Snowflake object (CREATE SEMANTIC VIEW) holding tables, relationships, facts, dimensions, metrics, synonyms and AI instructions. Define fill rate once and every tool uses the same definition.", "icon": "description"},
    {"name": "Cortex Analyst", "description": "Text-to-SQL that uses the semantic view to answer natural-language questions accurately.", "icon": "chat"},
    {"name": "Semantic Studio / Autopilot", "description": "The Snowsight authoring experience. Autopilot drafts a semantic view from your tables, which you then review and refine.", "icon": "auto_fix_high"},
])

render_split(
    you=["Paste 3 prompts", "Review the semantic view CoCo proposes", "Ask business questions"],
    coco=["Builds MEVO_FILL_RATE_SV with metrics and synonyms", "Answers questions through Cortex Analyst", "Adds stock risk and verified queries"],
)
render_new_chat()

st.info("""
:material/bolt: **Fast track.** The team already knows semantic views, so this session is about building one quickly **on Gold**
with CoCo, and getting fill-rate business rules right so the agent and CoWork give trustworthy answers.
""")

render_step(1, "Create the semantic view", 12)
render_whats_happening("`/semantic_studio` loads CoCo's semantic-view skill. It may ask a few questions or show a draft before creating it; answer and approve.")

PROMPT_3_1 = """/semantic_studio In MEVO_HOL.ANALYTICS, create a semantic view called MEVO_FILL_RATE_SV for use with Cortex Analyst. It should cover these tables: MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL, MEVO_HOL.GOLD.CUSTOMER_MONTHLY_FILL, MEVO_HOL.SILVER.DIM_CUSTOMER, MEVO_HOL.SILVER.DIM_PRODUCT, MEVO_HOL.SILVER.DIM_WAREHOUSE.

Include:
- Relationships between the tables following these rules:
  - Do NOT specify join_type. Omit it entirely (the proto enum doesn't accept string values like many_to_one)
  - Convention: left_table = fact/many side, right_table = dimension/one side (put the table with many rows as left_table)
  - Define primary_key.columns on dimension tables (DIM_CUSTOMER on CUSTOMER_ID, DIM_PRODUCT on SKU, DIM_WAREHOUSE on WAREHOUSE_ID) so the engine knows the "one" side
  - Use this template for each relationship:
    relationships:
      - name: <descriptive_name>
        left_table: <FACT_TABLE>
        right_table: <DIMENSION_TABLE>
        relationship_columns:
          - left_column: <FK_COLUMN>
            right_column: <PK_COLUMN>
  - Relationships needed: FACT_ORDER_LINE_FILL.CUSTOMER_ID -> DIM_CUSTOMER.CUSTOMER_ID, FACT_ORDER_LINE_FILL.SKU -> DIM_PRODUCT.SKU, FACT_ORDER_LINE_FILL.WAREHOUSE_ID -> DIM_WAREHOUSE.WAREHOUSE_ID, CUSTOMER_MONTHLY_FILL.CUSTOMER_ID -> DIM_CUSTOMER.CUSTOMER_ID
- Facts for key numeric columns: ORDERED_QTY, SHIPPED_QTY, SHORT_QTY, ORDERED_VALUE, SHIPPED_REVENUE, SHORT_VALUE, GROSS_MARGIN, UNIT_PRICE, UNIT_COST, PENALTY_EXPOSURE, UNITS_BELOW_TARGET
- Dimensions for categorical columns: ORDER_DATE, ORDER_MONTH, ORDER_TYPE, SHORT_SHIP_REASON, IS_SAME_DAY_SHIP, CUSTOMER_NAME, CHANNEL, COUNTRY, REGION, IS_CONTRACTED, ACCOUNT_MANAGER, PRODUCT_LINE, BRAND, VEHICLE_SEGMENT, SUPPLIER_NAME, SUPPLIER_COUNTRY, WAREHOUSE_NAME
- Add useful SYNONYMS (fill rate: "fill %", "order fill", "service level", "fail rate", "ship rate"; short-shipped units: "shorts", "short ships", "backorders"; shipped revenue: "sales", "net sales"; customer: "account", "distributor"; product line: "category"; TTX: "TTX brakes")
- Metrics: FILL_RATE = SUM(SHIPPED_QTY)/SUM(ORDERED_QTY); SHORT_SHIPPED_UNITS = SUM(SHORT_QTY); TOTAL_SALES = SUM(SHIPPED_REVENUE); GROSS_MARGIN_PCT = SUM(GROSS_MARGIN)/SUM(SHIPPED_REVENUE); SAME_DAY_SHIP_RATE = share of lines with IS_SAME_DAY_SHIP; LOST_SALES_VALUE = SUM(SHORT_VALUE); ORDER_COUNT = COUNT(DISTINCT ORDER_ID); TOTAL_PENALTY_EXPOSURE = SUM(PENALTY_EXPOSURE) from CUSTOMER_MONTHLY_FILL; CUSTOMERS_BELOW_TARGET = count of distinct customers where IS_BELOW_TARGET
- An AI_SQL_GENERATION instruction with domain context: Mevotech is a build-to-stock automotive aftermarket parts manufacturer. Fill rate is units shipped / units ordered; the company target is 94% and contracted customers have their own CONTRACT_FILL_RATE_TARGET (95-96%). Below target is a red flag. Always compute fill rate as a ratio of sums, never an average of line fill rates. "Today" is the latest ORDER_DATE in the data, so MTD, YTD and "this month" are relative to MAX(ORDER_DATE), not CURRENT_DATE. Penalty exposure only applies to contracted customers. Format fill rate as a percentage with one decimal.

Execute the SQL and confirm with DESCRIBE SEMANTIC VIEW."""

render_prompt("Prompt 3.1", "Create the Semantic View", PROMPT_3_1)
render_expected("DESCRIBE SEMANTIC VIEW lists 5 tables, the FILL_RATE and TOTAL_PENALTY_EXPOSURE metrics, and the synonyms. Takes 5 to 10 minutes.")
render_troubleshoot([
    ("Error about join_type", "Ask: *Remove join_type from every relationship and recreate.*"),
    ("*primary key* error on a relationship", "Ask: *Add primary keys on DIM_CUSTOMER, DIM_PRODUCT and DIM_WAREHOUSE and recreate.*"),
    ("CoCo asks lots of questions", "Reply: *Use the defaults from my prompt and create it.*"),
])

render_explanation("What this prompt does", """
This puts **Mevotech's business definitions in the data platform, not in each report**:

- **Fill rate** is always a ratio of sums. Averaging line-level fill rates would overweight small orders and give the wrong answer.
- **"Today"** is anchored to the latest order date, so MTD and YTD are correct whenever you run it.
- **Synonyms**: "fail rate", "fill %" and "service level" all resolve to the same metric.
- **Penalty exposure** is only for contracted accounts.

The agent, CoWork, dashboards, Teams and any tool that reads the semantic view all use the same definitions.
""")

render_step(2, "Ask business questions", 10)

PROMPT_3_2 = """Ask Cortex Analyst these questions using MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV:

1. What is our fill rate month to date versus the 94% target?
2. Which contracted customers are below their contract target this month, and what is our total penalty exposure?
3. What are the top 5 SKUs by short-shipped units in the last 3 months, and which supplier makes each one?
4. Show total sales and fill rate by product line for 2026 year to date, compared to the same period in 2025.

Show the generated SQL and results for each."""

render_prompt("Prompt 3.2", "Test with Business Questions", PROMPT_3_2)
render_expected("MTD fill rate around 91% vs 94%, about 5 contracted customers below target, and Pune Precision hub assemblies at the top of the SKU list.")

render_explanation("What each question validates", """
1. **MTD logic** anchored to the latest order date, and the 94% target from the instructions
2. **A cross-fact join** (CUSTOMER_MONTHLY_FILL with DIM_CUSTOMER) and contracted-only penalty logic
3. **Ranking with a fact-to-dimension hop** (SKU to supplier)
4. **Period-over-period** comparison, which is the question finance asks most often

:material/lightbulb: You can also try these in Snowsight under **AI & ML, then Cortex Analyst**, selecting `MEVO_FILL_RATE_SV`.
""")

render_step(3, "Expand with stock risk and verified queries", 10)

PROMPT_3_3 = """Expand MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV:

1. Add MEVO_HOL.GOLD.SKU_STOCK_RISK as a table with a relationship SKU_STOCK_RISK.SKU -> DIM_PRODUCT.SKU, with dimensions RISK_TIER and NEXT_PROMISED_DATE, facts WEEKS_OF_COVER, AVAILABLE_QTY and OPEN_PO_QTY, and a metric HIGH_RISK_SKU_COUNT.
2. Add 3 verified queries (questions with their exact SQL) for: "fill rate MTD vs target", "contracted customers below target this month with penalty exposure", and "high-risk SKUs by supplier".
3. Add a custom instruction: when a user asks "why" fill rate is low, break it down by SHORT_SHIP_REASON and PRODUCT_LINE.

Execute all SQL, then ask: "Which high-risk SKUs are from Indian suppliers and how many units did they short-ship last month?" """

render_prompt("Prompt 3.3", "Expand: Stock Risk + Verified Queries", PROMPT_3_3)

render_explanation("Going deeper: Autopilot, limits, ontology and Cortex Sense", """
**Verified queries** lock in the exact SQL for your most important questions, and Analyst uses them when a similar question is asked.

**Semantic View Autopilot** drafts a semantic view for you from your tables and query history, and can start from an existing BI model file.
You review and refine it in Semantic Studio instead of writing YAML by hand.

**Know the limits** (good to know before production):
- Querying a semantic view directly in SQL needs `AGG()` around metrics, and joins or subqueries around it are restricted. Use `SEMANTIC_VIEW(...)` for full control.
- It models relationships you declare. If a join path isn't declared, Analyst won't invent it.
- Accuracy comes from good descriptions, synonyms and verified queries, not from the table list alone.

**Beyond semantic views (materials):** **ontology** adds business concepts and how they relate (customer, contract, SKU, supplier), and
**Cortex Sense** gives agents and CoWork business context for questions the semantic layer doesn't cover. The facilitator covers where these fit.
""")

render_check("""Check Session 3, change nothing: DESCRIBE SEMANTIC VIEW MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV and confirm it has FILL_RATE, TOTAL_SALES and TOTAL_PENALTY_EXPOSURE metrics and includes SKU_STOCK_RISK. PASS or FAIL for each.""")
render_catch_up("""Catch me up on Session 3: create semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV over GOLD.FACT_ORDER_LINE_FILL, GOLD.CUSTOMER_MONTHLY_FILL and SILVER.DIM_CUSTOMER, DIM_PRODUCT, DIM_WAREHOUSE, with primary keys on the dimensions, no join_type, and metrics FILL_RATE = SUM(SHIPPED_QTY)/SUM(ORDERED_QTY), TOTAL_SALES = SUM(SHIPPED_REVENUE), TOTAL_PENALTY_EXPOSURE = SUM(PENALTY_EXPOSURE). "Today" is MAX(ORDER_DATE). Create it and DESCRIBE it.""")

render_presenter("""
**Timing:** budget 45 min: about 15 min of slides (Autopilot, limits, ontology, Cortex Sense), then hands-on. Step 1 is the slow one; Semantic Studio thinks before it writes.

**The line to land:** \"Fill rate is defined once, here. The agent, CoWork, dashboards and other tools all use this definition.\"
""")

render_key_concepts([
    {"term": "Ratio of sums", "definition": "The only correct way to aggregate a rate like fill rate across lines, customers or months."},
    {"term": "Verified queries", "definition": "Curated question-and-SQL pairs stored in the semantic view. They raise accuracy and consistency for high-value questions."},
    {"term": "Semantic layer shift-left", "definition": "Defining metrics in Snowflake instead of inside each BI file, so agents, dashboards and other tools share one definition."},
])

render_what_you_built([
    "MEVO_FILL_RATE_SV with 5 tables, fill-rate, sales and penalty metrics, and synonyms",
    "Validated MTD, penalty, SKU and year-over-year questions",
    "Expanded with SKU stock risk and verified queries",
])
