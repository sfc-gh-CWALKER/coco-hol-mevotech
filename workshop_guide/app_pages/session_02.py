import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_catch_up, render_presenter

render_session_header(2, "Silver & Gold: Dynamic Tables + Streams", "10:00 AM", "45 min", "Declarative Silver and Gold pipelines, plus a Stream + Task that raises red-flag short-ship alerts")

render_technologies_used([
    {"name": "Dynamic Tables", "description": "Declare the result you want as a SELECT and set a TARGET_LAG. Snowflake works out the dependency graph and refreshes incrementally where it can, with no orchestration code.", "icon": "autorenew"},
    {"name": "Streams", "description": "Change data capture on a table: a stream returns only the rows inserted, updated or deleted since you last consumed it.", "icon": "stream"},
    {"name": "Tasks", "description": "Scheduled or triggered SQL. With WHEN SYSTEM$STREAM_HAS_DATA a task only spends compute when new data has arrived.", "icon": "schedule"},
])

render_split(
    you=["Paste 4 prompts", "Open the Dynamic Tables graph in Snowsight", "Watch an alert fire"],
    coco=["Writes 8 Silver and 3 Gold Dynamic Tables", "Builds a stream and task for red-flag alerts", "Simulates a new ERP order and refreshes Gold"],
)
render_new_chat()

st.info("""
:material/insights: **Why Dynamic Tables?** Many teams build Silver and Gold with dozens of scheduled tasks and stored procedures,
while BI still reads the raw layer. Dynamic Tables let the BI team declare Silver and Gold once and let Snowflake keep them fresh.
That's less task plumbing, and a curated layer that BI and AI can both trust.
""")

render_step(1, "Build Silver", 10)
render_whats_happening("Silver fixes everything Session 1 found: duplicates removed, SKUs standardized, open lines flagged. You declare the result; Snowflake keeps it fresh.")

PROMPT_2_1 = """Build the SILVER layer in MEVO_HOL.SILVER as Dynamic Tables (warehouse MEVO_WH, TARGET_LAG = DOWNSTREAM) reading from MEVO_HOL.BRONZE:

1. DIM_CUSTOMER from RAW_CUSTOMERS: trimmed text, IS_CONTRACTED as BOOLEAN, CONTRACT_FILL_RATE_TARGET and PENALTY_RATE_PCT as NUMBER(5,4), plus a REGION column ('US' or 'Canada' from COUNTRY)
2. DIM_SUPPLIER from RAW_SUPPLIERS and DIM_WAREHOUSE from RAW_WAREHOUSES (typed and trimmed)
3. DIM_PRODUCT from RAW_PRODUCTS joined to RAW_SUPPLIERS (add SUPPLIER_NAME, SUPPLIER_COUNTRY, AVG_LEAD_TIME_DAYS)
4. ORDER_LINES from RAW_SALES_ORDER_LINES joined to RAW_SALES_ORDERS:
   - De-duplicate: keep only the latest LOAD_TS per LINE_ID (QUALIFY ROW_NUMBER)
   - Standardize SKU with UPPER(TRIM(SKU))
   - Bring in ORDER_DATE, CUSTOMER_ID, WAREHOUSE_ID, ORDER_TYPE from the header
   - Add IS_OPEN = TRUE when SHIPPED_QTY is NULL
5. INVENTORY_WEEKLY, PURCHASE_ORDERS and FORECAST_MONTHLY from the matching raw tables (typed dates and numbers, UPPER(TRIM(SKU)))

Add a COMMENT on every Dynamic Table. Execute all SQL, then show row counts and confirm ORDER_LINES has no duplicate LINE_IDs and every SKU joins to DIM_PRODUCT."""

render_prompt("Prompt 2.1", "Build the Silver Layer", PROMPT_2_1)
render_expected("8 Dynamic Tables in MEVO_HOL.SILVER. ORDER_LINES has about 4,400 rows (duplicates gone) and every SKU joins to DIM_PRODUCT.")

render_explanation("What this prompt does", """
Silver fixes every issue found in Bronze, declaratively:

```sql
CREATE OR REPLACE DYNAMIC TABLE MEVO_HOL.SILVER.ORDER_LINES
  TARGET_LAG = DOWNSTREAM
  WAREHOUSE = MEVO_WH
  COMMENT = 'De-duplicated, conformed order lines'
AS
SELECT l.LINE_ID, l.ORDER_ID, UPPER(TRIM(l.SKU)) AS SKU,
       o.ORDER_DATE, o.CUSTOMER_ID, o.WAREHOUSE_ID, o.ORDER_TYPE,
       l.ORDERED_QTY, l.SHIPPED_QTY, l.UNIT_PRICE, l.SHIP_DATE, l.SHORT_SHIP_REASON,
       l.SHIPPED_QTY IS NULL AS IS_OPEN
FROM BRONZE.RAW_SALES_ORDER_LINES l
JOIN BRONZE.RAW_SALES_ORDERS o ON o.ORDER_ID = l.ORDER_ID
QUALIFY ROW_NUMBER() OVER (PARTITION BY l.LINE_ID ORDER BY l.LOAD_TS DESC) = 1;
```

`TARGET_LAG = DOWNSTREAM` means "refresh me only when something downstream needs me". The Gold tables you build next set the actual freshness.
""")

render_step(2, "Build Gold", 12)
render_whats_happening("Gold is what Power BI, the agent and CoWork will read: one fact table and two business-ready summaries with fill rate, penalty exposure and stock risk.")

PROMPT_2_2 = """Build the GOLD layer in MEVO_HOL.GOLD as Dynamic Tables (warehouse MEVO_WH, TARGET_LAG = '1 hour') reading from MEVO_HOL.SILVER:

1. FACT_ORDER_LINE_FILL: one row per shipped order line (IS_OPEN = FALSE) joined to DIM_PRODUCT for UNIT_COST. Columns: LINE_ID, ORDER_ID, ORDER_DATE, ORDER_MONTH (DATE_TRUNC month), CUSTOMER_ID, SKU, WAREHOUSE_ID, ORDER_TYPE, ORDERED_QTY, SHIPPED_QTY, SHORT_QTY (ordered - shipped), LINE_FILL_RATE, UNIT_PRICE, UNIT_COST, ORDERED_VALUE, SHIPPED_REVENUE (shipped x price), SHORT_VALUE (short x price), GROSS_MARGIN (shipped x (price - cost)), IS_SAME_DAY_SHIP (ship date = order date), IS_FULL_SHIP, SHORT_SHIP_REASON.

2. CUSTOMER_MONTHLY_FILL: one row per CUSTOMER_ID and ORDER_MONTH with TOTAL_ORDERED_QTY, TOTAL_SHIPPED_QTY, TOTAL_SHIPPED_VALUE, FILL_RATE, the customer's CONTRACT_FILL_RATE_TARGET, IS_CONTRACTED, PENALTY_RATE_PCT, IS_BELOW_TARGET, UNITS_BELOW_TARGET = GREATEST(0, CEIL(target x ordered) - shipped), and PENALTY_EXPOSURE = TOTAL_SHIPPED_VALUE x PENALTY_RATE_PCT when the customer is contracted AND below target, otherwise 0 (this mirrors the contract credit clause).

3. SKU_STOCK_RISK: one row per SKU using the latest INVENTORY_WEEKLY snapshot. Include AVAILABLE_QTY (on hand - allocated), AVG_WEEKLY_DEMAND (ordered qty over the last 8 weeks of order data / 8), WEEKS_OF_COVER, OPEN_PO_QTY and NEXT_PROMISED_DATE from PURCHASE_ORDERS not yet received, FILL_RATE_LAST_8_WEEKS, supplier name and country, and a RISK_TIER: HIGH if weeks of cover < 2 or recent fill rate < 85%, MEDIUM if < 4 weeks or < 92%, else LOW.

Use the latest ORDER_DATE in the data as "today", not CURRENT_DATE. Add a COMMENT on every table and column comments on the metrics. Execute all SQL, then show the network fill rate by month for 2026 and the 5 customers furthest below target in the latest full month."""

render_prompt("Prompt 2.2", "Build the Gold Layer (Fill Rate Marts)", PROMPT_2_2)
render_expected("3 Gold Dynamic Tables. Network fill rate under 94% from August 2026, and Keystone Fleet Parts (C-1004) among the furthest below target.")
render_troubleshoot([
    ("*refresh mode FULL* message", "Expected. Snowflake explains why it chose FULL. Nothing to fix."),
    ("Gold tables are empty", "Silver must exist first. Ask: *Refresh all Silver then Gold dynamic tables and show row counts.*"),
    ("PENALTY_EXPOSURE is zero everywhere", "Check the latest full month, not the current partial month."),
])

render_explanation("What you should see", """
Open **Snowsight, then Monitoring, then Dynamic Tables** (or the Graph tab on any Gold table) to see the full dependency graph:
Bronze tables feed Silver, which feeds Gold.

The data tells a story:
- **Network fill rate**: dips each spring (suspension season) and has stayed below 94% since August 2026.
- **Keystone Fleet Parts Co. (C-1004)**, a contracted fleet account with a 95% target and 4% penalty, is far below target in Q4 2026.
- **Wheel hub assemblies** from Pune Precision Bearings (India) show HIGH risk in `SKU_STOCK_RISK`.

`PENALTY_EXPOSURE` follows the contract credit clause: if a contracted customer finishes the month below target, Mevotech credits
a percentage of that month's invoiced value. The contract text in Session 5 adds nuance, such as emergency-order exclusions and quarterly caps.

:material/autorenew: Check each Gold table's **refresh mode**. Snowflake tells you when a query (for example, one with window functions) needs FULL refresh,
and why. That's useful feedback for designing incremental pipelines.
""")

render_step(3, "Add a stream and task for alerts", 8)

PROMPT_2_3 = """In MEVO_HOL, set up change data capture for red-flag alerts:

1. Create an append-only STREAM called BRONZE.ORDER_LINES_STREAM on BRONZE.RAW_SALES_ORDER_LINES
2. Create a table GOLD.FILL_RATE_ALERTS (ALERT_TS, LINE_ID, ORDER_ID, CUSTOMER_ID, CUSTOMER_NAME, IS_CONTRACTED, SKU, ORDERED_QTY, SHIPPED_QTY, LINE_FILL_RATE, ALERT_REASON)
3. Create a TASK called GOLD.RED_FLAG_ALERT_TASK on warehouse MEVO_WH, scheduled every 5 minutes, WHEN SYSTEM$STREAM_HAS_DATA('BRONZE.ORDER_LINES_STREAM'), which inserts into FILL_RATE_ALERTS every new line from the stream where SHIPPED_QTY < 80% of ORDERED_QTY. Join to RAW_SALES_ORDERS and SILVER.DIM_CUSTOMER for customer details, and use UPPER(TRIM(SKU)). ALERT_REASON should say 'CONTRACTED CUSTOMER - PENALTY RISK' when the customer is contracted, otherwise 'LINE BELOW 80% FILL'.
4. Resume the task.

Execute all SQL and show the task status."""

render_prompt("Prompt 2.3", "Stream + Task for Red-Flag Alerts", PROMPT_2_3)
render_expected("The stream, the FILL_RATE_ALERTS table and RED_FLAG_ALERT_TASK in state **started**.")

render_explanation("What this prompt does", """
Streams and Dynamic Tables solve different problems:

| Use | When |
|-----|------|
| **Dynamic Table** | You want a continuously correct *result* (a mart, an aggregate, a cleaned table) |
| **Stream + Task** | You want to *react to each change*: an alert, a notification, a write-back, or calling an API |

The `WHEN SYSTEM$STREAM_HAS_DATA` clause means the task skips its run (and uses no warehouse) when nothing new has landed.
""")

render_step(4, "Watch the pipeline react", 10)
render_whats_happening("You play the ERP: a new short-shipped Keystone order lands in Bronze, and everything downstream updates by itself.")

PROMPT_2_4 = """Simulate new orders arriving from the ERP into MEVO_HOL.BRONZE:

1. Insert one new order header into RAW_SALES_ORDERS for customer C-1004 (Keystone Fleet Parts Co.) dated the latest ORDER_DATE in the data, order type 'Emergency', status 'Shipped', RECORD_SOURCE 'QUANTUM_ERP', LOAD_TS = CURRENT_TIMESTAMP.
2. Insert 3 lines for that order into RAW_SALES_ORDER_LINES: two wheel hub assembly SKUs (product line 'Wheel Hub Assemblies') with ORDERED_QTY 400 and SHIPPED_QTY 120, reason 'SUPPLIER_DELAY', and one control arm SKU fully shipped (200 of 200).
3. Run EXECUTE TASK GOLD.RED_FLAG_ALERT_TASK, wait a few seconds, and show the rows in GOLD.FILL_RATE_ALERTS.
4. Manually refresh the Gold dynamic tables (ALTER DYNAMIC TABLE ... REFRESH) and show Keystone's fill rate and penalty exposure for the latest month, before and after.
5. Show the refresh history for GOLD.CUSTOMER_MONTHLY_FILL, including the refresh action (INCREMENTAL or FULL).
6. Finally, SUSPEND the task so it doesn't run after the workshop."""

render_prompt("Prompt 2.4", "Watch the Pipeline React", PROMPT_2_4)
render_expected("2 new rows in FILL_RATE_ALERTS marked CONTRACTED CUSTOMER - PENALTY RISK, Keystone's fill rate lower after the refresh, and the task suspended.")
render_troubleshoot([
    ("No alerts after EXECUTE TASK", "Wait 10 seconds and query again; the task runs asynchronously."),
    ("Task fails on SKU join", "Ask: *Use UPPER(TRIM(SKU)) in the task insert and run it again.*"),
])

render_explanation("What this prompt does", """
This is the end-to-end flow in one step: **a new ERP record lands in Bronze, the Stream catches it, the Task raises a red-flag alert,
and the Dynamic Tables refresh Silver and Gold**. Keystone's penalty exposure goes up immediately, with no orchestration code anywhere.

In production, ADF keeps landing data in Bronze exactly as it does today. Everything downstream becomes declarative.
""")

render_check("""Check Session 2, change nothing: list the dynamic tables in MEVO_HOL.SILVER and MEVO_HOL.GOLD with row counts and scheduling state, confirm SILVER.ORDER_LINES has no duplicate LINE_IDs, and confirm GOLD.FILL_RATE_ALERTS has rows. PASS or FAIL for each.""")
render_catch_up("""Catch me up on Session 2. Build the Silver and Gold layers in MEVO_HOL from the Bronze tables exactly as described: Silver Dynamic Tables DIM_CUSTOMER, DIM_SUPPLIER, DIM_WAREHOUSE, DIM_PRODUCT, ORDER_LINES (latest LOAD_TS per LINE_ID, UPPER(TRIM(SKU)), IS_OPEN), INVENTORY_WEEKLY, PURCHASE_ORDERS, FORECAST_MONTHLY with TARGET_LAG = DOWNSTREAM; then Gold Dynamic Tables FACT_ORDER_LINE_FILL, CUSTOMER_MONTHLY_FILL and SKU_STOCK_RISK with TARGET_LAG = '1 hour', all on MEVO_WH. Skip the stream and task. Show row counts when done.""")

render_presenter("""
**Timing:** budget 45 min. Each prompt takes CoCo 1 to 3 minutes; the rest is reading the output.

**Demo moment:** open the Dynamic Tables graph after Step 2. It's the slide that sells declarative pipelines.

**If asked about incremental refresh:** the Gold aggregates choose FULL on this small data. Snowflake says why in the refresh-mode reason.
""")

render_key_concepts([
    {"term": "TARGET_LAG", "definition": "How stale a Dynamic Table is allowed to be. Set it on the tables people query (Gold), and use DOWNSTREAM on intermediate tables (Silver) so they refresh only when needed."},
    {"term": "Incremental refresh", "definition": "When the query allows it, Snowflake processes only changed rows instead of recomputing the whole table, which is cheaper and faster than a scheduled full rebuild."},
    {"term": "Append-only stream", "definition": "A stream that tracks only inserts. It's the cheapest option for event-style sources like order lines."},
    {"term": "Medallion for AI", "definition": "Agents and semantic views should sit on Gold. Clean keys, business-named columns and comments are what make AI answers accurate."},
])

render_what_you_built([
    "8 Silver Dynamic Tables: de-duplicated, standardized, conformed",
    "3 Gold Dynamic Tables: FACT_ORDER_LINE_FILL, CUSTOMER_MONTHLY_FILL, SKU_STOCK_RISK",
    "ORDER_LINES_STREAM + RED_FLAG_ALERT_TASK writing to FILL_RATE_ALERTS",
    "An end-to-end simulation from a new ERP order to a refreshed Gold layer and an alert",
])
