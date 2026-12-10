import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_catch_up, render_presenter

render_session_header(2, "Land and Prepare the Data", "10:30 AM", "30 min", "12 Bronze tables loaded as-is, then Silver and Gold fill-rate tables built to your team's standards")

render_technologies_used([
    {"name": "Medallion schemas", "description": "BRONZE (raw, as-landed), SILVER (cleaned, conformed), GOLD (business-ready), ANALYTICS (semantic view, search, agent).", "icon": "layers"},
    {"name": "Internal stage + INFER_SCHEMA", "description": "Land files in a Snowflake stage and let Snowflake detect column names and types. No hand-written DDL.", "icon": "table_chart"},
    {"name": "Your mevotech-bi-standards skill", "description": "The skill from Session 1 names, comments and saves every Silver and Gold table, so the prompts only describe the business logic.", "icon": "extension"},
])

render_split(
    you=["Download and unzip the data", "Paste 4 prompts in **CoCo Desktop**", "Approve SQL when CoCo asks"],
    coco=["Uploads the CSVs and creates 12 Bronze tables", "Profiles the data and reports what Silver must fix", "Builds Silver and Gold following your skill"],
)
render_new_chat()

st.info("""
:material/insights: **Why land raw first?** Bronze is loaded exactly as it arrives, with record source and load timestamp. Silver and Gold are
rebuilt from it, so BI tools and AI read business-ready tables, and you can always re-derive them if a rule changes.
""")

render_step(1, "Download the data and load Bronze", 10)
st.markdown("""
**Get the data onto your laptop first:**
1. Download the zip with all 12 CSVs: [mevotech_fill_rate_data.zip](https://github.com/sfc-gh-cwalker/coco-hol-mevotech/raw/main/workshop_guide/data/mevotech_fill_rate_data.zip)
2. Unzip it to a folder, for example `~/Downloads/mevotech_fill_rate_data/`
3. **CoCo Desktop:** paste Prompt 2.1 and it uploads the files for you with `PUT`.
   **Snowsight CoCo:** first upload the CSVs to the `MEVO_HOL.BRONZE.DATA` stage through the Horizon Catalog stage browser, then run Prompt 2.1 and skip the PUT step.
""")

PROMPT_2_1 = """The 12 Mevotech CSV files are in ~/Downloads/mevotech_fill_rate_data/ on my laptop.

1. Upload all CSV files to the stage @MEVO_HOL.BRONZE.DATA using PUT (AUTO_COMPRESS = FALSE, OVERWRITE = TRUE). If the files are already on the stage, skip this step.
2. Create a file format MEVO_HOL.BRONZE.CSV_FORMAT: CSV, PARSE_HEADER = TRUE, FIELD_OPTIONALLY_ENCLOSED_BY = '"', EMPTY_FIELD_AS_NULL = TRUE.
3. For every file, create a table in MEVO_HOL.BRONZE with the same name as the file (without .csv) using CREATE TABLE ... USING TEMPLATE with INFER_SCHEMA, then COPY INTO it with MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE.
   Tables: RAW_CUSTOMERS, RAW_PRODUCTS, RAW_SUPPLIERS, RAW_WAREHOUSES, RAW_SALES_ORDERS, RAW_SALES_ORDER_LINES, RAW_INVENTORY_SNAPSHOTS, RAW_PURCHASE_ORDERS, RAW_MANUAL_FORECAST, CUSTOMER_CONTRACTS, SHORT_SHIP_CASE_NOTES, SUPPLIER_DELAY_REPORTS
4. This is a Bronze layer: do NOT clean, trim, or de-duplicate anything. Load the data exactly as it arrives.

Execute all SQL."""

render_prompt("Prompt 2.1", "Upload & Load the 12 Bronze Tables", PROMPT_2_1)
render_expected("12 tables in MEVO_HOL.BRONZE. RAW_SALES_ORDER_LINES has about 4,500 rows. Takes 3 to 5 minutes, mostly the upload.")
render_troubleshoot([
    ("CoCo can't find the files", "Tell it the exact folder, e.g. *The files are in /Users/me/Downloads/mevotech_fill_rate_data*. On Windows use the full C:\\ path."),
    ("*PUT is not supported* (Snowsight)", "Snowsight can't read your laptop. Upload the CSVs to the stage in the Catalog stage browser, then re-run the prompt."),
    ("Zip downloaded as a page, not a file", "Right-click the link and choose **Save link as**."),
])

render_explanation("The 12 tables", """
| Table | Rows | Source | What it holds |
|-------|------|--------|---------------|
| RAW_CUSTOMERS | 20 | Salesforce | Distributors, retail chains, program groups and fleets, with contract fill-rate target and penalty rate |
| RAW_PRODUCTS | 40 | ERP | SKUs across 7 product lines and the TTX / Supreme / Original Grade brands, with cost, list price and supplier |
| RAW_SUPPLIERS | 8 | ERP | China, India and Taiwan suppliers with lead times and on-time % |
| RAW_WAREHOUSES | 4 | ERP | Mississauga, Toronto, US Midwest and US West DCs |
| RAW_SALES_ORDERS | ~1,800 | ERP | Order headers: customer, date, DC, order type (Stock / Emergency / Program) |
| RAW_SALES_ORDER_LINES | ~4,500 | ERP | **Ordered vs shipped qty**, unit price, ship date, short-ship reason |
| RAW_INVENTORY_SNAPSHOTS | ~4,100 | ERP | Weekly on-hand, allocated, on-order and safety stock per SKU |
| RAW_PURCHASE_ORDERS | ~400 | ERP | Supplier POs: promised vs received dates and quantities |
| RAW_MANUAL_FORECAST | ~1,100 | ERP | The planners' monthly forecast per SKU, uploaded to the ERP |
| CUSTOMER_CONTRACTS | 20 | Legal | Fill-rate, penalty and allocation clauses (text) |
| SHORT_SHIP_CASE_NOTES | 40 | Customer Service | Notes on short shipments (text) |
| SUPPLIER_DELAY_REPORTS | 25 | Sourcing | Supplier delay notices and recovery plans (text) |
""")

render_step(2, "Profile the raw data", 4)
PROMPT_2_2 = """Profile MEVO_HOL.BRONZE and give me a short data-quality report: row counts per table; in RAW_SALES_ORDER_LINES, LINE_IDs that appear more than once, SKUs that don't exactly match RAW_PRODUCTS (case or whitespace), and open lines where SHIPPED_QTY is NULL; and the raw fill rate SUM(SHIPPED_QTY)/SUM(ORDERED_QTY) on lines with a SHIPPED_QTY. Change nothing."""
render_prompt("Prompt 2.2", "Profile Bronze Data Quality", PROMPT_2_2)
render_expected("About 40 duplicated LINE_IDs, about 120 SKU mismatches (`mvt-ha-1008`, `' MVT-CA-1001 '`), some open lines, and a raw fill rate in the low 90s that isn't trustworthy yet.")

render_step(3, "Build Silver", 9)
render_whats_happening("Silver fixes everything the profile found. Notice the prompt is only business logic; the skill adds the comments, naming and saved DDL.")
PROMPT_2_3 = """$mevotech-bi-standards Build the Silver layer in MEVO_HOL.SILVER from MEVO_HOL.BRONZE:

1. DIM_CUSTOMER from RAW_CUSTOMERS: trimmed text, IS_CONTRACTED as BOOLEAN, CONTRACT_FILL_RATE_TARGET and PENALTY_RATE_PCT as NUMBER(5,4), plus REGION ('US' or 'Canada' from COUNTRY)
2. DIM_SUPPLIER from RAW_SUPPLIERS and DIM_WAREHOUSE from RAW_WAREHOUSES (typed and trimmed)
3. DIM_PRODUCT from RAW_PRODUCTS joined to RAW_SUPPLIERS (add SUPPLIER_NAME, SUPPLIER_COUNTRY, AVG_LEAD_TIME_DAYS)
4. ORDER_LINES from RAW_SALES_ORDER_LINES joined to RAW_SALES_ORDERS: keep only the latest LOAD_TS per LINE_ID, UPPER(TRIM(SKU)), bring in ORDER_DATE, CUSTOMER_ID, WAREHOUSE_ID, ORDER_TYPE, and IS_OPEN = TRUE when SHIPPED_QTY is NULL
5. INVENTORY_WEEKLY, PURCHASE_ORDERS and FORECAST_MONTHLY from the matching raw tables (typed dates and numbers, UPPER(TRIM(SKU)))

Then show row counts and confirm ORDER_LINES has no duplicate LINE_IDs and every SKU joins to DIM_PRODUCT."""
render_prompt("Prompt 2.3", "Build the Silver Layer", PROMPT_2_3)
render_expected("8 tables in MEVO_HOL.SILVER. ORDER_LINES has about 4,400 rows (duplicates gone) and every SKU joins to DIM_PRODUCT.")

render_step(4, "Build Gold", 10)
render_whats_happening("Gold is what the semantic view, the agent and CoWork will read: one fact table and two business-ready summaries.")
PROMPT_2_4 = """$mevotech-bi-standards Build the Gold layer in MEVO_HOL.GOLD from MEVO_HOL.SILVER. Use the latest ORDER_DATE in the data as "today".

1. FACT_ORDER_LINE_FILL: one row per shipped order line (IS_OPEN = FALSE) joined to DIM_PRODUCT for UNIT_COST. Columns: LINE_ID, ORDER_ID, ORDER_DATE, ORDER_MONTH, CUSTOMER_ID, SKU, WAREHOUSE_ID, ORDER_TYPE, ORDERED_QTY, SHIPPED_QTY, SHORT_QTY, LINE_FILL_RATE, UNIT_PRICE, UNIT_COST, ORDERED_VALUE, SHIPPED_REVENUE, SHORT_VALUE, GROSS_MARGIN (shipped x (price - cost)), IS_SAME_DAY_SHIP, IS_FULL_SHIP, SHORT_SHIP_REASON.
2. CUSTOMER_MONTHLY_FILL: per CUSTOMER_ID and ORDER_MONTH: TOTAL_ORDERED_QTY, TOTAL_SHIPPED_QTY, TOTAL_SHIPPED_VALUE, FILL_RATE, CONTRACT_FILL_RATE_TARGET, IS_CONTRACTED, PENALTY_RATE_PCT, IS_BELOW_TARGET, UNITS_BELOW_TARGET = GREATEST(0, CEIL(target x ordered) - shipped), and PENALTY_EXPOSURE = TOTAL_SHIPPED_VALUE x PENALTY_RATE_PCT when contracted AND below target, else 0.
3. SKU_STOCK_RISK: per SKU from the latest INVENTORY_WEEKLY snapshot: AVAILABLE_QTY, AVG_WEEKLY_DEMAND (last 8 weeks of orders / 8), WEEKS_OF_COVER, OPEN_PO_QTY and NEXT_PROMISED_DATE from open POs, FILL_RATE_LAST_8_WEEKS, supplier name and country, and RISK_TIER: HIGH if cover < 2 weeks or recent fill < 85%, MEDIUM if < 4 weeks or < 92%, else LOW.

Then show network fill rate by month for 2026 and the 5 customers furthest below target in the latest full month."""
render_prompt("Prompt 2.4", "Build the Gold Layer (Fill Rate Marts)", PROMPT_2_4)
render_expected("3 Gold tables. Network fill rate under 94% from August 2026, Keystone Fleet Parts (C-1004) among the furthest below target, and HIGH risk on the Pune wheel hub assemblies.")
render_troubleshoot([
    ("Gold tables are empty", "Silver must exist first. Ask: *Show row counts in SILVER, then rebuild Gold.*"),
    ("PENALTY_EXPOSURE is zero everywhere", "Check the latest full month, not the current partial month."),
])

render_explanation("Optional extra: a short-ship alert with a stream and a task (if there's time)", """
A **stream** returns only the rows added since you last read it; a **task** runs SQL on a schedule, and with `WHEN SYSTEM$STREAM_HAS_DATA` it only uses compute when new data has landed.
The stream sits on Bronze, because new ERP rows land there.

```text
In MEVO_HOL: create an append-only stream BRONZE.ORDER_LINES_STREAM on BRONZE.RAW_SALES_ORDER_LINES; a table GOLD.FILL_RATE_ALERTS
(ALERT_TS, LINE_ID, ORDER_ID, CUSTOMER_ID, CUSTOMER_NAME, IS_CONTRACTED, SKU, ORDERED_QTY, SHIPPED_QTY, LINE_FILL_RATE, ALERT_REASON);
and a task GOLD.RED_FLAG_ALERT_TASK on MEVO_WH every 5 minutes WHEN SYSTEM$STREAM_HAS_DATA that inserts new lines where
SHIPPED_QTY < 80% of ORDERED_QTY (join RAW_SALES_ORDERS and SILVER.DIM_CUSTOMER, UPPER(TRIM(SKU))). Then insert a new Keystone
(C-1004) emergency order with two wheel hub lines shipped 120 of 400, run EXECUTE TASK, show the alerts, and SUSPEND the task.
```
""")

render_check("""Check Session 2, change nothing: list tables in MEVO_HOL.BRONZE, SILVER and GOLD with row counts (expect 12, 8 and 3), confirm SILVER.ORDER_LINES has no duplicate LINE_IDs, and confirm the DDL for Silver and Gold is saved in sql/. PASS or FAIL for each.""")
render_catch_up("""Catch me up on Session 2: load the 12 Mevotech CSVs from ~/Downloads/mevotech_fill_rate_data/ into MEVO_HOL.BRONZE as-is with INFER_SCHEMA, then build Silver tables DIM_CUSTOMER, DIM_SUPPLIER, DIM_WAREHOUSE, DIM_PRODUCT, ORDER_LINES (latest LOAD_TS per LINE_ID, UPPER(TRIM(SKU)), IS_OPEN), INVENTORY_WEEKLY, PURCHASE_ORDERS, FORECAST_MONTHLY, and Gold tables FACT_ORDER_LINE_FILL, CUSTOMER_MONTHLY_FILL and SKU_STOCK_RISK exactly as described on this page, using $mevotech-bi-standards. Show row counts when done.""")

render_presenter("""
**Timing:** budget 30 min: about 5 min of slides, then hands-on. Start Prompt 2.1 straight away; the upload takes the longest. Explain the 12 tables while it runs.

**The line to land:** "Bronze is never cleaned in place. That's what makes everything downstream re-derivable."

**After Step 4:** if they built the optional reviewer in Session 1, have people run it (*use the bi-standards-review agent to review sql/*) if there's a minute.
""")

render_key_concepts([
    {"term": "Bronze layer", "definition": "Immutable, as-landed copies of source data with audit columns. Never cleaned in place."},
    {"term": "INFER_SCHEMA", "definition": "Detects column names and types from staged files, so you can create tables without writing DDL."},
    {"term": "Medallion for AI", "definition": "Agents and semantic views sit on Gold. Clean keys, business-named columns and comments make AI answers accurate."},
])

render_what_you_built([
    "12 Bronze tables (~12,000 rows) loaded exactly as delivered",
    "8 Silver tables: de-duplicated, standardized, conformed",
    "3 Gold tables: FACT_ORDER_LINE_FILL, CUSTOMER_MONTHLY_FILL, SKU_STOCK_RISK",
    "Every DDL saved in sql/ and built to your team's standards",
])
