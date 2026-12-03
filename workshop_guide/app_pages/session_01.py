import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_presenter

render_session_header(1, "Bronze: Land the Raw Data", "9:30 AM", "30 min", "MEVO_HOL database, medallion schemas, and 12 raw tables loaded from ERP and Salesforce extracts")

render_technologies_used([
    {"name": "Medallion schemas", "description": "BRONZE (raw, as-landed), SILVER (cleaned, conformed), GOLD (business-ready), ANALYTICS (semantic view, search, agent). The same idea as a raw Data Vault, staging and metrics-mart layering.", "icon": "layers"},
    {"name": "Internal stage + INFER_SCHEMA", "description": "Land files in a Snowflake stage and let Snowflake detect column names and types. No hand-written DDL.", "icon": "table_chart"},
    {"name": "Cortex Code Desktop", "description": "Reads the CSVs on your laptop, uploads them with PUT, and writes and runs the SQL, all from one prompt.", "icon": "terminal"},
])

render_split(
    you=["Paste 3 prompts", "Download and unzip the data", "Approve SQL when CoCo asks"],
    coco=["Creates the database, schemas, stage and warehouse", "Uploads the CSVs and creates 12 tables", "Profiles the data and reports what Silver must fix"],
)
render_new_chat()

st.info("""
:material/insights: **Why start here?** In many BI estates, most query traffic, including BI dashboards, **reads the raw
(Data Vault) layer directly**. Today we land data the same way (raw, with record source and load timestamp), then build
curated Silver and Gold layers so BI tools and AI read business-ready tables instead.
""")

render_step(1, "Create the database, schemas and warehouse", 5)
render_whats_happening("CoCo writes and runs the setup SQL. Nothing is loaded yet; this is the empty house the data moves into.")

PROMPT_1_1 = """Create the following Snowflake objects for the Mevotech Fill Rate workshop:

1. A database called MEVO_HOL
2. Four schemas in MEVO_HOL: BRONZE (raw landed data), SILVER (cleaned/conformed), GOLD (business-ready marts) and ANALYTICS (semantic view, search, agent). Add a short COMMENT to each schema describing its layer.
3. An internal stage called MEVO_HOL.BRONZE.DATA with a directory table enabled and server-side encryption
4. A warehouse called MEVO_WH: size SMALL, auto-suspend after 60 seconds, auto-resume enabled
5. Set the session context to MEVO_HOL.BRONZE and MEVO_WH

Execute all SQL and confirm each object was created."""

render_prompt("Prompt 1.1", "Create Database, Medallion Schemas & Warehouse", PROMPT_1_1)
render_expected("Confirmation of 1 database, 4 schemas (BRONZE, SILVER, GOLD, ANALYTICS), 1 stage and the MEVO_WH warehouse. Takes under a minute.")

render_explanation("What this prompt does", """
```sql
CREATE DATABASE MEVO_HOL;
CREATE SCHEMA MEVO_HOL.BRONZE    COMMENT = 'Raw data as landed from source systems';
CREATE SCHEMA MEVO_HOL.SILVER    COMMENT = 'Cleaned, typed, de-duplicated, conformed';
CREATE SCHEMA MEVO_HOL.GOLD      COMMENT = 'Business-ready marts for BI and AI';
CREATE SCHEMA MEVO_HOL.ANALYTICS COMMENT = 'Semantic views, search services, agents';
CREATE STAGE MEVO_HOL.BRONZE.DATA DIRECTORY = (ENABLE = TRUE) ENCRYPTION = (TYPE = 'SNOWFLAKE_SSE');
CREATE WAREHOUSE MEVO_WH WAREHOUSE_SIZE = 'SMALL' AUTO_SUSPEND = 60 AUTO_RESUME = TRUE;
```

:material/savings: **Cost note:** a 60-second auto-suspend and right-sized warehouses are two of the most common quick wins in a Snowflake health check.
""")

render_step(2, "Download the data and load Bronze", 12)
st.markdown("""
**Get the data onto your laptop first:**
1. Download the zip with all 12 CSVs: [mevotech_fill_rate_data.zip](https://github.com/sfc-gh-cwalker/coco-hol-mevotech/raw/main/workshop_guide/data/mevotech_fill_rate_data.zip)
2. Unzip it to a folder, for example `~/Downloads/mevotech_fill_rate_data/`
3. **CoCo Desktop:** paste Prompt 1.2 and it uploads the files for you with `PUT`.
   **Snowsight CoCo:** first upload the CSVs to the `MEVO_HOL.BRONZE.DATA` stage through the Horizon Catalog stage browser, then run Prompt 1.2 and skip the PUT step.
""")

PROMPT_1_2 = """The 12 Mevotech CSV files are in ~/Downloads/mevotech_fill_rate_data/ on my laptop.

1. Upload all CSV files to the stage @MEVO_HOL.BRONZE.DATA using PUT (AUTO_COMPRESS = FALSE, OVERWRITE = TRUE). If the files are already on the stage, skip this step.
2. Create a file format MEVO_HOL.BRONZE.CSV_FORMAT: CSV, PARSE_HEADER = TRUE, FIELD_OPTIONALLY_ENCLOSED_BY = '"', EMPTY_FIELD_AS_NULL = TRUE.
3. For every file, create a table in MEVO_HOL.BRONZE with the same name as the file (without .csv) using CREATE TABLE ... USING TEMPLATE with INFER_SCHEMA, then COPY INTO it with MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE.
   Tables: RAW_CUSTOMERS, RAW_PRODUCTS, RAW_SUPPLIERS, RAW_WAREHOUSES, RAW_SALES_ORDERS, RAW_SALES_ORDER_LINES, RAW_INVENTORY_SNAPSHOTS, RAW_PURCHASE_ORDERS, RAW_MANUAL_FORECAST, CUSTOMER_CONTRACTS, SHORT_SHIP_CASE_NOTES, SUPPLIER_DELAY_REPORTS
4. This is a Bronze layer: do NOT clean, trim, or de-duplicate anything. Load the data exactly as it arrives.

Execute all SQL."""

render_prompt("Prompt 1.2", "Upload & Load the 12 Bronze Tables", PROMPT_1_2)
render_expected("12 tables in MEVO_HOL.BRONZE. RAW_SALES_ORDER_LINES has about 4,500 rows. Takes 3 to 5 minutes, mostly the upload.")
render_troubleshoot([
    ("CoCo can't find the files", "Tell it the exact folder, e.g. *The files are in /Users/me/Downloads/mevotech_fill_rate_data*. On Windows use the full C:\\ path."),
    ("*PUT is not supported* (Snowsight)", "Snowsight can't read your laptop. Upload the CSVs to the stage in the Catalog stage browser, then re-run the prompt."),
    ("*Numeric value out of range* on COPY", "Ask: *Drop and recreate that table with INFER_SCHEMA, then load it again.*"),
    ("Zip downloaded as a page, not a file", "Right-click the link and choose **Save link as**."),
])

render_explanation("What this prompt does", """
Loads every source extract **as-is** into Bronze. Each row carries `RECORD_SOURCE` (QUANTUM_ERP or SALESFORCE) and `LOAD_TS`, the same audit columns a Data Vault satellite keeps.

```sql
CREATE OR REPLACE TABLE RAW_SALES_ORDER_LINES
  USING TEMPLATE (SELECT ARRAY_AGG(OBJECT_CONSTRUCT(*))
    FROM TABLE(INFER_SCHEMA(LOCATION => '@MEVO_HOL.BRONZE.DATA/RAW_SALES_ORDER_LINES.csv',
                            FILE_FORMAT => 'CSV_FORMAT')));
COPY INTO RAW_SALES_ORDER_LINES FROM @MEVO_HOL.BRONZE.DATA/RAW_SALES_ORDER_LINES.csv
  FILE_FORMAT = CSV_FORMAT MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE;
```

**The tables:**

| Table | Rows | Source | What it holds |
|-------|------|--------|---------------|
| RAW_CUSTOMERS | 20 | Salesforce | Distributors, retail chains, program groups and fleets, with contract fill-rate target and penalty rate |
| RAW_PRODUCTS | 40 | ERP | SKUs across 7 product lines and the TTX / Supreme / Original Grade brands, with cost, list price and supplier |
| RAW_SUPPLIERS | 8 | ERP | China, India and Taiwan suppliers with lead times and on-time %  |
| RAW_WAREHOUSES | 4 | ERP | Mississauga, Toronto, US Midwest and US West DCs |
| RAW_SALES_ORDERS | ~1,800 | ERP | Order headers: customer, date, DC, order type (Stock / Emergency / Program) |
| RAW_SALES_ORDER_LINES | ~4,500 | ERP | **Ordered vs shipped qty**, unit price, ship date, short-ship reason |
| RAW_INVENTORY_SNAPSHOTS | ~4,100 | ERP | Weekly on-hand, allocated, on-order and safety stock per SKU |
| RAW_PURCHASE_ORDERS | ~400 | ERP | Supplier POs: promised vs received dates and quantities |
| RAW_MANUAL_FORECAST | ~1,100 | ERP | The planners' monthly Excel forecast per SKU, uploaded to the ERP |
| CUSTOMER_CONTRACTS | 20 | Legal | Fill-rate, penalty and allocation clauses (text) |
| SHORT_SHIP_CASE_NOTES | 40 | Customer Service | Notes on short shipments (text) |
| SUPPLIER_DELAY_REPORTS | 25 | Sourcing | Supplier delay notices and recovery plans (text) |
""")

render_step(3, "Profile the raw data", 5)
render_whats_happening("Bronze is loaded exactly as it arrived, mess included. CoCo finds the problems the next session has to fix.")

PROMPT_1_3 = """Profile the Bronze layer in MEVO_HOL.BRONZE and report:

1. Every table with its row count, ordered by row count descending
2. Data quality issues in RAW_SALES_ORDER_LINES that Silver will need to fix:
   - LINE_IDs that appear more than once (re-delivered records)
   - SKU values that don't exactly match a SKU in RAW_PRODUCTS (case or whitespace issues)
   - Open lines where SHIPPED_QTY is NULL
3. The overall raw fill rate: SUM(SHIPPED_QTY) / SUM(ORDERED_QTY) for lines with a SHIPPED_QTY (ignoring duplicates for now)

Format the results as a short data-quality report."""

render_prompt("Prompt 1.3", "Verify & Profile Bronze Data Quality", PROMPT_1_3)
render_expected("A short report: about 40 duplicated LINE_IDs, about 120 SKU mismatches, some open lines, and a raw fill rate in the low 90s. Details below.")

render_explanation("What you should see", """
- **12 tables, about 12,000 rows** in total.
- **About 40 duplicated LINE_IDs**: the same order line re-delivered by the source with a later `LOAD_TS`.
- **About 120 SKU mismatches**: lowercase codes (`mvt-ha-1008`) and padded codes (`' MVT-CA-1001 '`) that won't join to the product master.
- **Open lines** from the last two days of data with no shipped quantity yet. These must be excluded from fill rate.
- A raw fill rate in the low 90s. That's close, but **not trustworthy until Silver fixes the issues above**, which is exactly the point of a medallion design.
""")

render_check("""Check Session 1, change nothing: list the tables in MEVO_HOL.BRONZE with row counts, and confirm there are 12 and that MEVO_WH exists with auto-suspend 60. Answer PASS or FAIL.""")

render_presenter("""
**Timing:** budget 30 min. The first 10 always go to someone whose login or download didn't work; walk the room while the others start.

**The line to land:** \"Bronze is never cleaned in place. That's what makes everything downstream re-derivable.\"
""")

render_key_concepts([
    {"term": "Bronze layer", "definition": "Immutable, as-landed copies of source data with audit columns (record source, load timestamp). Never cleaned in place, so you can always re-derive downstream layers."},
    {"term": "INFER_SCHEMA", "definition": "A table function that detects column names and types from staged files, so you can create tables without writing DDL."},
    {"term": "PUT", "definition": "Uploads local files to an internal stage. CoCo Desktop can run it directly because it runs on your laptop."},
])

render_what_you_built([
    "MEVO_HOL database with BRONZE, SILVER, GOLD and ANALYTICS schemas",
    "MEVO_WH warehouse (Small, auto-suspend 60s)",
    "12 Bronze tables (~12,000 rows) loaded exactly as delivered",
    "A data-quality profile showing what Silver has to fix",
])
