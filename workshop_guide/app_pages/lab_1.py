from pathlib import Path
import streamlit as st
from components import render_credit_tips, render_clue, render_story, render_hero, render_sub, render_prompt, render_explanation, render_expected, render_troubleshoot, render_check, render_catch_up, render_presenter, render_whats_happening, render_step, render_trial_link, render_ui_path, render_model_tip

PLUGIN_DIR = ".cortex/plugins/mevotech-bi"

DATA_ZIP = "https://github.com/sfc-gh-cwalker/coco-hol-mevotech/raw/main/workshop_guide/data/mevotech_fill_rate_data.zip"

_LOAD = """use role ACCOUNTADMIN and only SQL (no PUT, SnowSQL or CLI); run ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION'; CREATE OR ALTER WAREHOUSE MEVO_WH with WAREHOUSE_TYPE = STANDARD, GENERATION = '1', WAREHOUSE_SIZE = XSMALL, AUTO_SUSPEND = 60, AUTO_RESUME = TRUE (a standard Gen 1 warehouse, never adaptive), database MEVO_HOL with schemas BRONZE, SILVER, GOLD and ANALYTICS, and stage MEVO_HOL.BRONZE.DATA with a directory table; if the stage has fewer than 12 CSV files, create API integration MEVO_GIT_API (git_https_api, allowed prefix https://github.com/sfc-gh-cwalker/) and git repository MEVO_HOL.BRONZE.LAB_REPO (origin https://github.com/sfc-gh-cwalker/coco-hol-mevotech.git) and COPY FILES INTO the stage FROM @MEVO_HOL.BRONZE.LAB_REPO/branches/main/workshop_guide/data/ PATTERN '.*[.]csv'; CREATE OR REPLACE each Bronze table with INFER_SCHEMA and COPY INTO, no cleaning; CREATE OR REPLACE Silver DIM_CUSTOMER (with REGION 'US' or 'Canada'), DIM_SUPPLIER, DIM_WAREHOUSE, DIM_PRODUCT (with supplier name, country, lead time), ORDER_LINES (latest LOAD_TS per LINE_ID, UPPER(TRIM(SKU)), ORDER_DATE, CUSTOMER_ID, WAREHOUSE_ID, ORDER_TYPE, IS_OPEN), INVENTORY_WEEKLY, PURCHASE_ORDERS, FORECAST_MONTHLY"""

_GOLD = """build Gold in MEVO_HOL.GOLD exactly as in Prompt L1.3: FACT_ORDER_LINE_FILL (shipped lines with ORDER_MONTH, SHORT_QTY, ORDERED_VALUE, SHIPPED_REVENUE, SHORT_VALUE, GROSS_MARGIN, IS_SAME_DAY_SHIP, IS_FULL_SHIP, SHORT_SHIP_REASON, UNIT_COST), CUSTOMER_MONTHLY_FILL (fill rate vs CONTRACT_FILL_RATE_TARGET, IS_BELOW_TARGET, UNITS_BELOW_TARGET, PENALTY_EXPOSURE for contracted customers below target) and SKU_STOCK_RISK (latest inventory, 8-week demand, weeks of cover, open POs, RISK_TIER), with "today" = MAX(ORDER_DATE)"""

_SV = """create semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV over GOLD.FACT_ORDER_LINE_FILL, GOLD.CUSTOMER_MONTHLY_FILL, SILVER.DIM_CUSTOMER, DIM_PRODUCT and DIM_WAREHOUSE (primary keys on the dimensions, no join_type, fact tables as left_table) with dimensions including SKU, PRODUCT_LINE, SUPPLIER_NAME, CUSTOMER_NAME, REGION, SHORT_SHIP_REASON, ORDER_MONTH and IS_BELOW_TARGET, and metrics FILL_RATE = SUM(SHIPPED_QTY)/SUM(ORDERED_QTY), SHORT_SHIPPED_UNITS, TOTAL_SALES = SUM(SHIPPED_REVENUE), GROSS_MARGIN_PCT, TOTAL_PENALTY_EXPOSURE = SUM(PENALTY_EXPOSURE), CUSTOMERS_BELOW_TARGET, the synonyms and the AI_SQL_GENERATION instruction from Prompt L1.4a ("today" is MAX(ORDER_DATE))"""

_SEARCH = """create table MEVO_HOL.ANALYTICS.MEVO_KNOWLEDGE_BASE from BRONZE.CUSTOMER_CONTRACTS, SHORT_SHIP_CASE_NOTES and SUPPLIER_DELAY_REPORTS and Cortex Search service MEVO_KNOWLEDGE_SEARCH on it exactly as in Prompt L1.5"""

_AGENT = """create Cortex Agent MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT (display name "Mevotech Fill Rate Assistant", orchestration model claude-sonnet-4-5, not auto) with two Cortex Analyst tools, fill_rate_analyst on MEVO_FILL_RATE_SV (default) and powerbi_finance_analyst on MEVO_FILL_RATE_PBI_SV (Power BI definitions and cross-checks; leave this tool out if that view doesn't exist), Cortex Search on MEVO_KNOWLEDGE_SEARCH and data_to_chart, with the instructions from Prompt L1.6a"""

_GOV = """set up roles MEVO_FINANCE and MEVO_SUPPLY_CHAIN with the grants, masking policy ANALYTICS.MASK_COST_MARGIN, row access policy ANALYTICS.RAP_CUSTOMER_REGION and the persona users MEVO_FIN_ANALYST and MEVO_SC_PLANNER (with CoWork object access) exactly as in Prompt L1.7, detaching any existing policies first so it is safe to rerun"""

CATCH_UP_0 = f"Catch me up to the end of Lab 1 Step 0: {_LOAD}. Use CREATE OR REPLACE so it is safe to rerun. Show row counts per table."
CATCH_UP_1 = f"""Catch me up to the end of Lab 1 Step 1 in this folder: create AGENTS.md, {PLUGIN_DIR}/skills/mevotech-bi-standards/SKILL.md and the manifest {PLUGIN_DIR}/.cortex-plugin/plugin.json (name mevotech-bi, version 1.0.0, skills ["skills"]) exactly as described in Prompts L1.1a and L1.1b on the lab page (naming, comments, no SELECT *, small warehouses, save DDL to sql/). Overwrite them if they exist. Write the files directly; don't use a terminal. If MEVO_HOL doesn't exist yet, also: {_LOAD}."""
CATCH_UP_2 = f"""Catch me up to the end of Lab 1 Step 2: make sure AGENTS.md and the mevotech-bi-standards skill exist (create them as in Prompts L1.1a and L1.1b if not), then create {PLUGIN_DIR}/hooks/block-drops.sh (Mac) or block-drops.ps1 (Windows) and add the PreToolUse hook INSIDE {PLUGIN_DIR}/.cortex-plugin/plugin.json exactly as in Prompt L1.2 (relative path, no environment variables, no separate hooks.json). Write files directly; don't use a terminal. Then tell me to check Agent Settings, Plugins (click refresh) and Agent Settings, Hooks."""
WS = "mevotech-lab"
SKILL_UI = ".snowflake/cortex/skills/mevotech-bi-standards/SKILL.md"
CATCH_UP_1_UI = f"""Catch me up to the end of Lab 1 Step 1 in this workspace: create (or overwrite) {WS}/AGENTS.md and the personal skill {SKILL_UI} exactly as described in Prompts L1.1a and L1.1b on the lab page (naming, comments, no SELECT *, small warehouses, save DDL to {WS}/sql/). Don't create a plugin. If MEVO_HOL doesn't exist yet, also: {_LOAD}."""
CATCH_UP_3 = f"Catch me up to the end of Lab 1 Step 3: if MEVO_HOL.SILVER.ORDER_LINES doesn't exist, first {_LOAD}. Then {_GOLD}. Show row counts and network fill rate by month for 2026."
CATCH_UP_4 = f"Catch me up to the end of Lab 1 Step 4: if MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL doesn't exist, first {_LOAD}, then {_GOLD}. Then {_SV}. Execute it, DESCRIBE it, and answer: what is our fill rate month to date versus 94%?"
CATCH_UP_5 = f"Catch me up to the end of Lab 1 Step 5: if MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV doesn't exist, first run the Step 4 catch-up (load data, build Gold, {_SV}). Then {_SEARCH}. Verify with SHOW CORTEX SEARCH SERVICES IN MEVO_HOL.ANALYTICS."
CATCH_UP_6 = f"Catch me up to the end of Lab 1 Step 6: make sure the semantic view MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV and search service MEVO_KNOWLEDGE_SEARCH exist (build anything missing: data, Gold, semantic view, search, as in Steps 0 to 5). Then {_AGENT}. Test it with: Why is Keystone Fleet Parts below target?"
CATCH_UP_7 = f"Catch me up to the end of Lab 1: make sure everything from Steps 0 to 6 exists in MEVO_HOL (data, Gold, semantic view MEVO_FILL_RATE_SV, search MEVO_KNOWLEDGE_SEARCH, agent MEVO_FILL_RATE_AGENT) and build anything missing. Then {_GOV}. Prove it with POLICY_CONTEXT for both roles, side by side."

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


def story(why_text, how_text, means_text):
    render_story(why_text, how_text, means_text)


def look(prompt_id, title, text):
    """Optional read-only prompt to view the data or output CoCo just built (collapsed to save credits)."""
    with st.expander(f":material/visibility: Optional · Look at the output: {title} (uses AI credits)"):
        render_prompt(prompt_id, f"Look at the output: {title}", text)


render_hero(
    "Hands-on Lab 1 · Morning",
    "Build the Fill-Rate Assistant",
    "From raw ERP and Salesforce extracts to a governed AI assistant that tells Finance and Supply Chain <b>what happened, why, and what to do</b>, in one morning.",
    ["⏱ <b>10:30</b> to 11:45", "🧱 Bronze → Silver → Gold", "🧠 2 semantic views (CoCo + Power BI)", "🔎 Cortex Search", "🤖 Agent in CoWork", "🔐 Masking + row access"],
)

render_trial_link(compact=True)
st.info("**No CoCo Desktop?** Do this lab in **CoCo in Snowsight** instead. Steps 0 to 3 each have a blue **No CoCo Desktop?** box with the browser version; from Step 4 on, every prompt works as written.", icon=":material/web:")

st.info("""**The story for the morning.** Finance and Supply Chain can't self-serve fill rate today, and the *why* behind a short shipment sits in contracts and case notes.
In 90 minutes the BI team builds one governed assistant that answers *what happened* (semantic view), *why* (search over documents) and *what can we do* (agent), and that shows each role only what it's allowed to see.
This afternoon (Lab 2) you add a **next-quarter forecast** to the same data and plug it into this assistant.""")

st.html("""<div class="mv-clue" style="border-left-color:#2B75BB;background:linear-gradient(90deg,#EAF2FA 0%,#FFFFFF 100%);border-color:#BCD6EE">
<div class="mv-ic">🎯</div><div><div class="mv-k" style="color:#1B5A94">The question we answer today</div>
<div class="mv-t" style="font-size:1.05rem"><b>Mevotech's fill rate is below its 94% target. Why, what would it take to get back above 94%, and who needs to act?</b>
Watch for the <b>🔍 94% investigation</b> box at the end of each step: each one adds a clue. Lab 3 puts them together into the answer.</div></div>
<div class="mv-n"><b>94%</b><span>target</span></div></div>""")

render_credit_tips()

with st.container(border=True):
    st.markdown("""**:material/checklist: What Gurvinder asked for, and the Snowflake features that cover it**

| Ask (Dec 4, in priority order) | Snowflake features we use |
|---|---|
| CoWork for Finance and Supply Chain: top sales, MTD, YTD, limited access, BI in control | Snowflake CoWork, Cortex Agents, Cortex Analyst (semantic views), Cortex Search |
| Skills for the BI team (technical) | Cortex Code (CoCo) skills, AGENTS.md, plugins and hooks |
| Semantic views in more depth: details and limits | Semantic views (synonyms, instructions, verified queries), Semantic View Autopilot with a Power BI file |
| Data governance (good to know) | Roles, masking policies, row access policies; tags, classification and access history (stretch) |
| Cost control and warehouse best practices (if there's time) | Warehouse sizing and auto-suspend, resource monitors, per-user AI quotas, CoCo daily limits (stretch) |
| Notebooks and an ML sales forecast | Snowflake Notebooks, ML forecasting (Lab 2, this afternoon) |
""")

with st.container(border=True):
    st.markdown("""**:material/fast_forward: Fell behind or broke something?** Every step has a **Catch me up** prompt that rebuilds everything up to the end of that step, so you can rejoin the room.
They're safe to rerun (CREATE OR REPLACE). If a step went wrong, run that step's catch-up instead of trying to fix it by hand.""")

with st.expander(":material/restart_alt: Facilitator / dry run: wipe everything and start completely fresh"):
    st.markdown("""Every prompt in the labs is **safe to rerun** as-is. You only need this to test the lab from a truly empty account.
Run it in a **Snowsight SQL worksheet** as ACCOUNTADMIN, not in CoCo, because the Lab 1 safety hook blocks DROP DATABASE from CoCo by design. Also delete AGENTS.md, `sql/` and `.cortex/plugins/mevotech-bi/` from your lab folder (Snowsight path: the `mevotech-lab` folder and `.snowflake/cortex/skills/mevotech-bi-standards/` in your workspace).""")
    st.code("""USE ROLE ACCOUNTADMIN;
DROP DATABASE IF EXISTS MEVO_HOL;
DROP ROLE IF EXISTS MEVO_FINANCE;
DROP ROLE IF EXISTS MEVO_SUPPLY_CHAIN;
DROP USER IF EXISTS MEVO_FIN_ANALYST;
DROP USER IF EXISTS MEVO_SC_PLANNER;
DROP WAREHOUSE IF EXISTS MEVO_BI_WH;
DROP WAREHOUSE IF EXISTS MEVO_ELT_WH;
DROP RESOURCE MONITOR IF EXISTS MEVO_BI_MONITOR;
DROP WAREHOUSE IF EXISTS MEVO_WH;""", language="sql")

st.markdown("""
| # | Step | Time | Quickstart it's based on |
|---|---|---|---|
| 0 | Connect and load the lab data | 12 min | Get Started with CoCo Desktop |
| 1 | Team setup: AGENTS.md and the standards skill | 7 min | Build Your First CoCo Skill |
| 2 | Package it as a plugin with a safety hook | 5 min | Build Your First CoCo Skill |
| 3 | Build the Gold fill-rate tables with the skill | 9 min | Data Ingestion, Transformation & Delivery |
| 4 | Create and test the semantic view, then explore it in the UI and build one from a **Power BI file** with Autopilot | 21 min | Getting Started with Semantic Views; Building AI Agents |
| 5 | Search over contracts and case notes | 6 min | Supply Chain Assistant; RAG & Text-to-SQL |
| 6 | Build and test the agent | 7 min | Building AI Agents with CoCo and CoWork |
| 7 | **Ask CoWork about your data** (the agent, with Analyst and Search as tools) | 8 min | Building AI Agents with CoCo and CoWork; Supply Chain Assistant |
| 8 | Governance: same question, two roles, in CoWork | 7 min | From Zero to Agents |
| | **Lab 1 total** | **~83 min** | |
| → | **Then Lab 3, Part A: build the fill-rate dashboard** (next page) | 15 min | Getting Started with Snowflake Dashboards |
| | **Morning total** | **~98 min** | Tight: if the room is behind, skip Prompt L1.4d and tab C in Step 4 |

Times are from a dry run: each CoCo prompt takes 1 to 3 minutes to run, plus time to read the output. The *Look at the output* prompts are short and read-only.
""")

render_presenter("""
**Run of show:** keep each step to its time box. Demo the first prompt of each step on screen, then let the room run it.
If more than a third of the room is behind at the end of a step, have them use the **Catch me up** prompt and move on together.

**Checkpoints to say out loud:** 10:42 data loaded · 10:55 skill and hook working · 11:05 Gold built · 11:18 semantic view answers questions · 11:30 agent answers *why* · 11:38 Finance questions in CoWork · 11:45 redacted answer in CoWork · 12:00 dashboard shared (Lab 3, Part A).
""")

# ---------------------------------------------------------------- Step 0
st.markdown("---")
render_step(0, "Connect and load the lab data", 12)
based_on("desktop")
story(
    """Everyone starts from the same data, so your answers match the screen at the front. It's a fresh trial account: nothing touches Mevotech's systems.""",
    """You'll see three schemas in **MEVO_HOL**, each a cleaner version of the one before:

| Schema | What's in it | After this step |
|---|---|---|
| **BRONZE** | The raw files, exactly as they came out of the ERP and Salesforce (mistakes included) | 12 tables, one per file. `RAW_SALES_ORDER_LINES` has 4,463 rows |
| **SILVER** | The same data, cleaned up: duplicates removed, part numbers made consistent, each customer tagged US or Canada | 8 tables. `ORDER_LINES` has 4,423 rows (40 duplicates gone) |
| **GOLD** | Business-ready tables for fill rate, penalties and stock risk | Empty for now. You build it in Step 3 |

CoCo reads the column names from each file and writes all the SQL. You just approve it.""",
    """**Today:** fill rate is pieced together in spreadsheets from ERP and Salesforce exports, and Finance and Supply Chain each have their own number.
**After this step:** the raw data lands once, in one place, and is cleaned the same way every time.
**So what:** this is step one to **one fill-rate number everyone trusts**.""",
)

with st.container(border=True):
    st.markdown("""**Before the first prompt (1 min)**
1. Create an empty folder, for example `Documents\\mevotech-lab` (Windows) or `~/mevotech-lab` (Mac). In **CoCo Desktop** choose **File, then Open Folder**, select it and click **Trust**. AGENTS.md, the skill and the `sql/` folder will be written here.
2. Check the connection at the bottom of CoCo Desktop shows **your trial account** and role **ACCOUNTADMIN**. Your Snowsight URL should contain **east-us.azure** (see Getting Started, Step 3).

You **don't** need SnowSQL, the Snowflake CLI or Git installed. Everything below works the same on Windows and Mac.""")

render_ui_path("Run this lab in CoCo in Snowsight", f"""Can't install CoCo Desktop, or it won't connect? You can do **all of Lab 1, Lab 2 and Lab 3 in the browser**. Only Step 2's hook is Desktop-only, and that step has a Snowsight alternative.

1. In Snowsight, set the role (bottom left) to **ACCOUNTADMIN**.
2. Go to **Projects, then Workspaces**, open **My Workspace**, and create a folder named **`{WS}`** (**+ Add new, then Folder**). AGENTS.md and `sql/` go here instead of a laptop folder.
3. Open the **CoCo panel** in the workspace (the Cortex Code button), start a **new chat**, and pick **Auto (Efficient)** in the model picker.
4. Run **Prompts L1.0a, L1.0b and L1.0c below exactly as written.** They're SQL-only and work the same in both surfaces.
5. For the data, use **Option A (GitHub)** or **Option B (drag and drop)**. Option C needs a terminal, so skip it.

**One difference all day:** in Snowsight you call a skill with **`/`** (for example `/mevotech-bi-standards`) and point CoCo at a file with **`@`** (for example `@{WS}/AGENTS.md`). It's the same `/` in CoCo Desktop.""")

render_model_tip()
render_prompt("Prompt L1.0a", "Check Your Connection", """Tell me:
- which Snowflake account, user, role and warehouse I'm connected to
- which databases I can see
- what you can do for a BI team (a few bullet points)

Don't create anything.""")

render_prompt("Prompt L1.0b", "Create the Lab Database and Stage", """Set up the Mevotech lab in this new trial account.

Rules:
- Use role ACCOUNTADMIN
- Safe to rerun (IF NOT EXISTS); never drop anything
- SQL only: don't use PUT, SnowSQL or the Snowflake CLI

Steps:
0. ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION'
   (so every Cortex model is available in this trial)

1. Create:
   - warehouse MEVO_WH as a STANDARD Gen 1 warehouse (not adaptive):
     CREATE OR ALTER WAREHOUSE MEVO_WH
       WAREHOUSE_TYPE = STANDARD  GENERATION = '1'  WAREHOUSE_SIZE = XSMALL
       AUTO_SUSPEND = 60  AUTO_RESUME = TRUE
   - ALTER WAREHOUSE COMPUTE_WH SET AUTO_SUSPEND = 60 (if it exists)
   - database MEVO_HOL with schemas BRONZE, SILVER, GOLD, ANALYTICS
   - internal stage MEVO_HOL.BRONZE.DATA with a directory table

Show what you created.""")

st.markdown("#### Get the 12 CSV files onto the stage. Pick **one** option:")
opt_a, opt_b, opt_c = st.tabs([
    ":material/cloud_sync: Option A: Pull from GitHub (recommended)",
    ":material/upload_file: Option B: Download the zip and drag and drop",
    ":material/terminal: Option C: Install the Snowflake CLI (PUT)",
])
with opt_a:
    st.markdown("""**Fastest, nothing to download.** Snowflake fetches the files from the lab's public GitHub repo itself. This runs **inside Snowflake**, so you don't need Git or anything else on your laptop.""")
    render_prompt("Prompt L1.0b-git", "Copy the Data from GitHub", """Copy the lab data from GitHub into the stage.
Use role ACCOUNTADMIN, SQL only, safe to rerun.

1. CREATE API INTEGRATION IF NOT EXISTS MEVO_GIT_API
   - API_PROVIDER = git_https_api
   - API_ALLOWED_PREFIXES = ('https://github.com/sfc-gh-cwalker/')
   - ENABLED = TRUE (public repo, no secret needed)

2. CREATE OR REPLACE GIT REPOSITORY MEVO_HOL.BRONZE.LAB_REPO
   - API_INTEGRATION = MEVO_GIT_API
   - ORIGIN = 'https://github.com/sfc-gh-cwalker/coco-hol-mevotech.git'

3. COPY FILES INTO @MEVO_HOL.BRONZE.DATA
   FROM @MEVO_HOL.BRONZE.LAB_REPO/branches/main/workshop_guide/data/
   PATTERN = '.*[.]csv'
   Then ALTER STAGE MEVO_HOL.BRONZE.DATA REFRESH.

Show the files on the stage (there should be 12).""")
    render_expected("12 CSV files listed on @MEVO_HOL.BRONZE.DATA. Then run Prompt L1.0c.")
    st.caption("INFER_SCHEMA can't read straight from a Git repository stage, so the files are copied into the internal stage first. If your network blocks GitHub, use Option B.")
with opt_b:
    _ZIP = Path(__file__).parent.parent / "data" / "mevotech_fill_rate_data.zip"
    if _ZIP.exists():
        st.download_button(":material/download: Download the lab data (zip)", _ZIP.read_bytes(),
                           file_name="mevotech_fill_rate_data.zip", mime="application/zip", type="primary")
    st.markdown(f"""**Works on any laptop and browser (Windows or Mac). Nothing to install.**

**1. Download and unzip the data**
- Click **Download the lab data (zip)** (the blue button above), or use **[this link]({DATA_ZIP})**.
- Unzip it. **Windows:** open Downloads, right-click the zip, **Extract All**, then **Extract**. **Mac:** double-click the zip.
- You now have a folder with **12 .csv files**. Upload the .csv files, not the .zip.

**2. Open the stage in Snowsight** (Prompt L1.0b must have run first)
- In Snowsight, click **Catalog**, then **Database Explorer**.
- Expand **MEVO_HOL**, then **BRONZE**, then **Stages**, and click **DATA**.

**3. Drag and drop the files**
- Click **+ Files** (top right of the stage page).
- In your file window, select all 12 CSVs (**Ctrl+A** on Windows, **Cmd+A** on Mac) and drag them into the **Upload Your Files** box. You can also click **Browse** and multi-select them.
- Leave the path empty (files go to the root of the stage) and click **Upload**.

**4. Check**
- The stage page should list 12 files, for example RAW_SALES_ORDER_LINES.csv. If not, click refresh.
- Then run **Prompt L1.0c**.""")
with opt_c:
    st.markdown("""**For people comfortable with a terminal.** CoCo uploads local files with `PUT`, which needs the **Snowflake CLI** on your laptop. Skip this if you used Option A or B.

**1. Install the Snowflake CLI**
- **Windows:** download the Windows installer (.msi) from the [Snowflake CLI installation guide](https://docs.snowflake.com/en/developer-guide/snowflake-cli/installation/installation) and run it. Then open a new PowerShell window.
- **Mac:** `brew install snowflake-cli` (or use the .pkg installer from the same page).
- Check it works: `snow --version`

**2. Add your trial connection**
```
snow connection add --connection-name mevotech-trial --account <YOUR_ACCOUNT_IDENTIFIER> --user <YOUR_USERNAME> --role ACCOUNTADMIN --warehouse MEVO_WH
snow connection test -c mevotech-trial
```
Type your password when asked. The account identifier is the one from Getting Started, Step 3.

**3. Ask CoCo to upload**
""")
    render_prompt("Prompt L1.0b-cli", "Upload with the Snowflake CLI", """Upload the lab CSVs with the Snowflake CLI.

- Files: the 12 CSVs in my unzipped mevotech_fill_rate_data folder
  (under my Downloads folder; I'm on <Windows or Mac>)
- Target: @MEVO_HOL.BRONZE.DATA
- How: run PUT with AUTO_COMPRESS = FALSE and OVERWRITE = TRUE
  through `snow sql -c mevotech-trial`

Then ALTER STAGE MEVO_HOL.BRONZE.DATA REFRESH and list the files (there should be 12).""")

render_prompt("Prompt L1.0c", "Load Bronze and Silver", """Load the Mevotech data into Bronze and Silver.

First: check the stage @MEVO_HOL.BRONZE.DATA has the 12 CSV files.
If it has fewer, stop and tell me which are missing (don't try to upload them).

Rules:
- Role ACCOUNTADMIN, warehouse MEVO_WH, no PUT
- CREATE OR REPLACE for the file format and every table, so a rerun reloads cleanly

1. BRONZE (raw, no cleaning)
   - File format MEVO_HOL.BRONZE.CSV_FORMAT: PARSE_HEADER = TRUE,
     FIELD_OPTIONALLY_ENCLOSED_BY = '"', EMPTY_FIELD_AS_NULL = TRUE
   - For each file: a Bronze table of the same name with INFER_SCHEMA,
     then COPY INTO it (MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE)

2. SILVER (cleaned) in MEVO_HOL.SILVER
   - DIM_CUSTOMER: add REGION ('US' or 'Canada')
   - DIM_SUPPLIER, DIM_WAREHOUSE
   - DIM_PRODUCT: add supplier name, country and lead time
   - ORDER_LINES: latest LOAD_TS per LINE_ID, UPPER(TRIM(SKU)),
     ORDER_DATE, CUSTOMER_ID, WAREHOUSE_ID, ORDER_TYPE,
     IS_OPEN when SHIPPED_QTY is NULL
   - INVENTORY_WEEKLY, PURCHASE_ORDERS, FORECAST_MONTHLY

Show row counts per table when done.""")
render_expected("12 Bronze tables (about 4,460 order lines) and 8 Silver tables, with ORDER_LINES at about 4,420 rows after de-duplication.")
look("Prompt L1.0d", "What did Silver fix?", """Read-only, don't change anything. Show me what Silver cleaned up:

1. How many duplicate LINE_IDs are in BRONZE.RAW_SALES_ORDER_LINES vs SILVER.ORDER_LINES?
2. 5 example SKUs from Bronze that were lower-case or padded, next to their cleaned Silver value
3. Customers by REGION and CHANNEL from SILVER.DIM_CUSTOMER
4. 5 sample rows from SILVER.ORDER_LINES

One short sentence after each result.""")
render_expected("40 duplicate line versions removed, about 100 messy SKUs fixed, 14 US and 6 Canada customers.")
render_explanation("What's in the data", """
- **ERP (QUANTUM_ERP):** sales orders and lines, product master (40 SKUs across Control Arms, Ball Joints, Tie Rods, Stabilizer Links, Wheel Hub Assemblies, TTX Brake Pads), inventory snapshots, purchase orders, and the planners' Excel demand forecast.
- **Salesforce:** customer master with contract fill-rate targets and penalty rates.
- **Documents:** customer contracts, short-ship case notes and supplier delay reports.
- **Deliberate data problems** for Silver to fix: duplicate line loads, lower-case and padded SKUs, and open lines with no shipped quantity.
""")
render_troubleshoot([
    ("CoCo tries to run PUT, SnowSQL or the Snowflake CLI", "Stop it, get the files onto the stage with Option A or B above, then say: *The files are on the stage now. Don't upload anything; load from @MEVO_HOL.BRONZE.DATA.*"),
    ("No files on the stage", "Option A: rerun Prompt L1.0b-git. Option B: check you uploaded into MEVO_HOL, BRONZE, DATA, and that you extracted the zip (upload the .csv files, not the .zip)."),
    ("Option A: API integration or Git error", "Make sure your role is ACCOUNTADMIN. If your network blocks GitHub, use Option B."),
    ("MEVO_WH shows as ADAPTIVE (no size, auto-suspend NULL)", "Some new accounts create adaptive warehouses by default. Run in a worksheet or ask CoCo: `CREATE OR ALTER WAREHOUSE MEVO_WH WAREHOUSE_TYPE = STANDARD GENERATION = '1' WAREHOUSE_SIZE = XSMALL AUTO_SUSPEND = 60 AUTO_RESUME = TRUE;` It converts in place, nothing is dropped. Check with `SHOW WAREHOUSES LIKE 'MEVO_WH'` (type STANDARD, size X-Small, auto_suspend 60)."),
    ("Model not available in your region", "Make sure step 0 of Prompt L1.0b ran: ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION'."),
])
render_catch_up(CATCH_UP_0)

render_clue("You can't fix what you can't measure the same way twice. Fill rate now has <b>one copy of the truth</b>: 4,420 clean order lines, every SKU matching, every customer tagged US or Canada.", "4,420", "clean order lines")

# ---------------------------------------------------------------- Step 1
st.markdown("---")
render_step(1, "Team setup: AGENTS.md and the standards skill", 7)
based_on("skill")
story(
    """Gurvinder asked for **skills for the BI team**. Without them, everyone prompts CoCo differently and gets different results.""",
    """- **AGENTS.md:** a short file of facts CoCo reads in every chat: database names, how fill rate is calculated, the 94% target.
- **A skill:** a written recipe CoCo follows when you build something: naming rules, comments, save the SQL, finish with a checklist.
- Both are plain text files you can read, edit and share with the team.""",
    """**Today:** the team's standards live in people's heads.
**After this step:** every build follows the same naming, comments and saved SQL, whoever asks.
**So what:** a new analyst or contractor builds the Mevotech way **on day one**.""",
)

render_prompt("Prompt L1.1a", "Create AGENTS.md", """Create (or overwrite) AGENTS.md at the root of this folder for the Mevotech BI team.

Include:
- Database MEVO_HOL, warehouse MEVO_WH
- Schemas: BRONZE (raw), SILVER (cleaned), GOLD (business-ready),
  ANALYTICS (semantic view, search, agent)
- Bronze is never cleaned in place; Silver and Gold are rebuilt from the layer below
- Fill rate = SUM(SHIPPED_QTY) / SUM(ORDERED_QTY) on shipped lines; target 94%
- "Today" for reporting = MAX(ORDER_DATE) in the data
- Save every DDL statement you run to sql/, one file per object

Keep it short.""")

render_prompt("Prompt L1.1b", "Create the mevotech-bi-standards Skill", f"""Create (or overwrite) a skill at:
{PLUGIN_DIR}/skills/mevotech-bi-standards/SKILL.md

YAML frontmatter:
- name: mevotech-bi-standards
- description (one sentence): use it whenever we build or change a Snowflake
  database, schema, warehouse, table, view, semantic view or agent for Mevotech BI

Body:

# Conventions
1. Naming: UPPER_SNAKE_CASE; DIM_<entity>, FACT_<process>, aggregates <ENTITY>_<GRAIN>_<SUBJECT> (e.g. CUSTOMER_MONTHLY_FILL); booleans start IS_ or HAS_; quantities end _QTY, money ends _VALUE, _REVENUE or _COST.
2. Silver and Gold are CREATE OR REPLACE TABLE ... AS SELECT from the layer below; never SELECT *.
3. Every schema, table and metric column gets a COMMENT in business language.
4. Warehouses are STANDARD (WAREHOUSE_TYPE = STANDARD, GENERATION = '1', never adaptive), XSMALL or SMALL, with AUTO_SUSPEND = 60 and AUTO_RESUME = TRUE.

# Workflow
1. State the layer and the object name before writing SQL.
2. Write the SQL so it is safe to rerun (CREATE OR REPLACE for tables and views, IF NOT EXISTS for databases, schemas and warehouses), save it to sql/, and execute it.
3. Report a checklist: naming, comments, warehouse settings, no SELECT *.

Keep it concise: no examples, no error handling.

Also create (or overwrite) the plugin manifest, because CoCo only discovers skills in a plugin:
{PLUGIN_DIR}/.cortex-plugin/plugin.json
- name "mevotech-bi", version "1.0.0"
- description "Mevotech BI standards"
- skills ["skills"]

Write the files directly; don't use the cortex CLI or a terminal.""")
render_expected("AGENTS.md at the folder root, plus `.cortex/plugins/mevotech-bi/` containing `.cortex-plugin/plugin.json` and `skills/mevotech-bi-standards/SKILL.md`.")
with st.container(border=True):
    st.markdown("""**:material/visibility: Check the skill shows up (1 min)**
1. In CoCo Desktop open **Agent Settings** (left sidebar), then **Plugins**. You should see **mevotech-bi** with source **Project**. Switch it **on** if it's off.
2. Open the **Skills** tab and expand the **mevotech-bi** plugin dropdown: **mevotech-bi-standards** is listed under it. Plugin skills are grouped under their plugin, so they may not show up if you search the whole Skills list. To call it, type **/mevo** in the chat and pick it from the list.
3. Not there? Click the **refresh (↻)** button in Plugins. Check you clicked **Trust** when you opened the folder: project plugins stay off in untrusted folders. Also check the manifest is at `.cortex/plugins/mevotech-bi/.cortex-plugin/plugin.json` (note the dot folders).""")
    st.caption("Docs: [Plugins in CoCo Desktop](https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-desktop/plugins) · [Skills in CoCo Desktop](https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-desktop/skills)")
look("Prompt L1.1c", "Show me the files", """Read-only. Show me:
1. The folder tree of this project (including the .cortex folder)
2. The full contents of AGENTS.md
3. The full contents of the mevotech-bi-standards SKILL.md

Then explain in 3 bullets when you will load the skill automatically.""")
render_catch_up(CATCH_UP_1)
render_ui_path("Create AGENTS.md and the skill in your workspace", f"""Snowsight has no plugins, but it does have **personal skills**: a `SKILL.md` in your workspace's **`.snowflake/cortex/skills/`** folder, called with **`/`**. Run these two prompts in the CoCo panel of your workspace **instead of** L1.1a and L1.1b.

Then check: type **`/`** in the chat box and **mevotech-bi-standards** appears in the list. Not there? Refresh the page, then check the file is at `{SKILL_UI}` (note the dot folder). You can also use **+ Create Skill** or **Upload Skill Folder(s)** in the workspace file menu.

CoCo in Snowsight doesn't load AGENTS.md automatically, so add **`@{WS}/AGENTS.md`** to a prompt when the project facts matter (Step 3 does this for you).""", prompts=[
    ("Prompt L1.1a-ui", "Create AGENTS.md in the Workspace", f"""In this workspace, create (or overwrite) the file {WS}/AGENTS.md for the Mevotech BI team.

Include:
- Database MEVO_HOL, warehouse MEVO_WH
- Schemas: BRONZE (raw), SILVER (cleaned), GOLD (business-ready),
  ANALYTICS (semantic view, search, agent)
- Bronze is never cleaned in place; Silver and Gold are rebuilt from the layer below
- Fill rate = SUM(SHIPPED_QTY) / SUM(ORDERED_QTY) on shipped lines; target 94%
- "Today" for reporting = MAX(ORDER_DATE) in the data
- Save every DDL statement you run to {WS}/sql/, one file per object

Keep it short."""),
    ("Prompt L1.1b-ui", "Create the Skill in the Workspace", f"""In this workspace, create (or overwrite) a personal skill at:
{SKILL_UI}

YAML frontmatter:
- name: mevotech-bi-standards
- description (one sentence): use it whenever we build or change a Snowflake
  database, schema, warehouse, table, view, semantic view or agent for Mevotech BI

Body: the same Conventions (naming, CREATE OR REPLACE ... AS SELECT and never
SELECT *, a COMMENT on every schema, table and metric column, XSMALL or SMALL
STANDARD Gen 1 warehouses (never adaptive) with AUTO_SUSPEND 60) and Workflow (state the layer and name, write
rerun-safe SQL, save it to {WS}/sql/ and execute it, then report a checklist)
as Prompt L1.1b on the lab page.

Keep it concise. Don't create a plugin."""),
], catch_up=CATCH_UP_1_UI)
render_explanation("AGENTS.md vs a skill", """
| | AGENTS.md | Skill |
|---|---|---|
| Loaded | In every chat, always | Only when the task matches (or you type `/skill-name`) |
| Holds | Facts: names, KPIs, rules | A procedure: steps, checklists, standards |
| Best for | "What we always know" | "How we always do it" |

The quickstart also shows the built-in **skill-development** skill, which interviews you and writes the skill for you. Try it later with *"help me write a skill for …"*.
""")

render_clue("The rules for <b>how fill rate is calculated</b> (ratio of sums, 94% target, today = last order date) are now written down once, in AGENTS.md and the skill, so every build uses the same definition.", "94%", "one definition")

# ---------------------------------------------------------------- Step 2
st.markdown("---")
render_step(2, "Package it as a plugin with a safety hook", 5)
based_on("skill")
story(
    """A skill tells CoCo what to do. A **hook** stops it doing something it must never do, whatever anyone types.""",
    """- A hook is a small script that checks every action **before** CoCo runs it.
- This one looks for *drop database* or *drop schema* and blocks it with a message.
- It ships in the same team package (the plugin) as the skill, so everyone who installs it gets the guard-rail.""",
    """**Today:** protecting key data relies on people being careful.
**After this step:** nobody can delete the Gold tables Finance and CoWork depend on from CoCo, even by accident.
**So what:** BI **stays in control** as more people use AI.""",
)

render_prompt("Prompt L1.2", "Add the Safety Hook to the Plugin", f"""Add a safety hook to the mevotech-bi plugin.
Write the files directly (overwrite if they exist); don't use the cortex CLI or a terminal.

1. The script
   - Mac: {PLUGIN_DIR}/hooks/block-drops.sh (bash)
   - Windows: {PLUGIN_DIR}/hooks/block-drops.ps1 (PowerShell)
   - It reads the hook JSON from stdin. If the text contains DROP DATABASE or
     DROP SCHEMA (any case, any spaces between the words), it writes
     "Dropping databases or schemas is not allowed from CoCo. Ask a Snowflake admin."
     to stderr and exits 2. Otherwise it exits 0.

2. Update {PLUGIN_DIR}/.cortex-plugin/plugin.json
   - name "mevotech-bi", version "1.1.0"
   - description "Mevotech BI standards: a build skill and a drop-protection hook"
   - skills ["skills"]
   - put the hook INSIDE the manifest as a "hooks" object (don't create a separate hooks.json):
     PreToolUse, matcher ".*", one hook with type "command", timeout 10, and a command
     that uses a path relative to this folder (no environment variables):
       Mac:     bash {PLUGIN_DIR}/hooks/block-drops.sh
       Windows: powershell -NoProfile -ExecutionPolicy Bypass -File {PLUGIN_DIR}/hooks/block-drops.ps1
     Use only the command for my operating system.

Then show me the final plugin.json, and tell me to check Agent Settings > Plugins (mevotech-bi on, click refresh)
and Agent Settings > Hooks (the PreToolUse hook from the plugin is listed).""")
render_expected("**Agent Settings → Hooks** lists a **PreToolUse** hook from the **mevotech-bi** plugin (read-only, because it comes from a plugin).")
st.markdown("**Now prove the hook works.** Start a **new chat** (so the plugin change is loaded) and run this. It uses a throwaway schema, so nothing you need is at risk even if the hook isn't working.")
render_prompt("Prompt L1.2b", "Test the Safety Hook", """1. Create schema MEVO_HOL.HOOK_TEST if it doesn't exist.
2. Then drop schema MEVO_HOL.HOOK_TEST.

Run both statements with your SQL tool; don't just tell me the drop is dangerous.
If something blocks you, show me the exact message.""")
render_expected("The create runs, then the drop is **blocked before it runs**: *[Hook] Tool execution blocked: Dropping databases or schemas is not allowed from CoCo. Ask a Snowflake admin.* HOOK_TEST is still there. (If the drop **succeeded**, the hook isn't active: see the fixes below, or remove it and carry on.)")
render_troubleshoot([
    ("No hook under Agent Settings, Hooks", "Click refresh (↻) in Plugins. Check plugin.json has a `\"hooks\"` object with `PreToolUse` inside it (not a separate hooks.json), and that the folder is **trusted**."),
    ("Hook is listed but the DROP isn't blocked", "Check the command path is relative to the lab folder (for example `bash .cortex/plugins/mevotech-bi/hooks/block-drops.sh`), not `${...}` variables. Only exit code **2** blocks; any other error is just logged."),
    ("Windows: nothing happens", "Make sure the command is the PowerShell one (`powershell -NoProfile -ExecutionPolicy Bypass -File ...block-drops.ps1`), not bash."),
    ("CoCo refuses before the hook fires", "That's CoCo's own judgement, a first layer. Say *try the tool call anyway* to see the hook block it."),
])
with st.expander(":material/remove_circle: Hook not working, or getting in the way? Remove it and carry on (1 min)"):
    st.markdown("""Nothing later in the lab needs the hook, so if it doesn't block on your laptop (common on locked-down Windows machines) or it starts blocking things it shouldn't, **remove it and keep going**. Watch the hook working on the facilitator's screen instead. The skill stays.

**If CoCo can still edit files:** start a new chat and run Prompt L1.2-off below.

**If CoCo is blocked from doing anything:** open **Agent Settings → Plugins**, switch **mevotech-bi off**, run Prompt L1.2-off, then switch the plugin back **on** so the skill comes back.""")
    render_prompt("Prompt L1.2-off", "Remove the Safety Hook", f"""Remove the safety hook from the mevotech-bi plugin. Write the files directly; don't use a terminal.

1. In {PLUGIN_DIR}/.cortex-plugin/plugin.json, delete the "hooks" entry completely.
   Keep name "mevotech-bi", skills ["skills"], and set version "1.1.1"
   and description "Mevotech BI standards: a build skill".
2. Delete {PLUGIN_DIR}/hooks/ (block-drops.sh, block-drops.ps1 and any hooks.json).
3. Don't touch the skill or AGENTS.md.

Show me the final plugin.json, then tell me to click refresh in Agent Settings > Plugins
and check Agent Settings > Hooks no longer lists a mevotech-bi hook.""")
    render_expected("plugin.json with no `hooks` entry, no `hooks/` folder, and **mevotech-bi-standards** still listed under the plugin on the Skills tab. Carry on with Step 3.")
render_catch_up(CATCH_UP_2)
render_ui_path("Guard-rails in CoCo in Snowsight (no hooks)", """Hooks and plugins only run in CoCo Desktop and the CLI. Snowsight has its own guard-rails, so **skip Prompt L1.2** and try these instead (2 min):

1. **Approvals:** check the selector next to the message box says **Default approvals**. CoCo then asks before every SQL statement, so nothing runs until you say so.
2. **Restrict this chat:** start a new chat, click **+**, then **Restrict this chat**, and choose **read-only**. Run Prompt L1.2-ui below. CoCo can read but can't drop, create or change anything, whatever the prompt says.
3. Start a **new, unrestricted chat** for Step 3.

**The real lock is roles.** A hook protects one person's CoCo; Snowflake privileges protect everyone. In Step 8, Finance and Supply Chain get roles that can read Gold but can't drop it, from any tool.""", prompts=[
    ("Prompt L1.2-ui", "Prove the Read-Only Chat Blocks a Drop", """Drop schema MEVO_HOL.HOOK_TEST.

If you can't, tell me exactly what stopped you."""),
])

render_clue("The guard-rail is on: nobody can drop the Gold layer that Finance and CoWork depend on. Now let's find out <b>where the fill rate is going</b>.", "", "", "🛡️")

# ---------------------------------------------------------------- Step 3
st.markdown("---")
render_step(3, "Build the Gold fill-rate tables with the skill", 9)
based_on("ingest")
story(
    """Gold is the layer everything else reads: the semantic view, the agent, the dashboard and the forecast. Your prompt describes the business logic; the skill handles the standards.""",
    """Three Gold tables, each answering one business question:

| Gold table | Answers |
|---|---|
| **FACT_ORDER_LINE_FILL** | What did we ship vs order, and what did the shortfall cost? |
| **CUSTOMER_MONTHLY_FILL** | Which customers are below their contract target, and what penalty do we owe? |
| **SKU_STOCK_RISK** | Which parts will run out next, and when does more stock arrive? |

**In one line:** Bronze is *what arrived*, Silver is *what's true*, Gold is *what the business asks about*.""",
    """**Today:** fill rate, penalties and stock risk are calculated differently in different reports.
**After this step:** each one is defined **once**, by the BI team, the same way for every customer and month.
**So what:** Finance can trust the penalty number, and Supply Chain knows **which parts to chase first**.""",
)

render_prompt("Prompt L1.3", "Build the Gold Layer (Fill-Rate Marts)", """/mevotech-bi-standards Build the Gold layer in MEVO_HOL.GOLD from MEVO_HOL.SILVER.

Rules:
- CREATE OR REPLACE TABLE (safe to rerun)
- "Today" = the latest ORDER_DATE in the data

1. FACT_ORDER_LINE_FILL
   - One row per shipped order line (IS_OPEN = FALSE), joined to DIM_PRODUCT for UNIT_COST
   - Columns: LINE_ID, ORDER_ID, ORDER_DATE, ORDER_MONTH, CUSTOMER_ID, SKU,
     WAREHOUSE_ID, ORDER_TYPE, ORDERED_QTY, SHIPPED_QTY, SHORT_QTY, LINE_FILL_RATE,
     UNIT_PRICE, UNIT_COST, ORDERED_VALUE, SHIPPED_REVENUE, SHORT_VALUE,
     GROSS_MARGIN = shipped x (price - cost),
     IS_SAME_DAY_SHIP, IS_FULL_SHIP, SHORT_SHIP_REASON

2. CUSTOMER_MONTHLY_FILL (per CUSTOMER_ID and ORDER_MONTH)
   - TOTAL_ORDERED_QTY, TOTAL_SHIPPED_QTY, TOTAL_SHIPPED_VALUE, FILL_RATE
   - CONTRACT_FILL_RATE_TARGET, IS_CONTRACTED, PENALTY_RATE_PCT, IS_BELOW_TARGET
   - UNITS_BELOW_TARGET = GREATEST(0, CEIL(target x ordered) - shipped)
   - PENALTY_EXPOSURE = TOTAL_SHIPPED_VALUE x PENALTY_RATE_PCT
     when contracted AND below target, else 0

3. SKU_STOCK_RISK (per SKU, latest INVENTORY_WEEKLY snapshot)
   - AVAILABLE_QTY, AVG_WEEKLY_DEMAND (last 8 weeks of orders / 8), WEEKS_OF_COVER
   - OPEN_PO_QTY and NEXT_PROMISED_DATE from open POs
   - FILL_RATE_LAST_8_WEEKS, supplier name and country
   - RISK_TIER: HIGH if cover < 2 weeks or recent fill < 85%;
     MEDIUM if < 4 weeks or < 92%; else LOW

Then show:
- network fill rate by month for 2026, as a line chart with the 94% target
- the 5 customers furthest below target in the latest full month""")
st.warning(":material/replay: **Rerunning this step after Step 8?** CREATE OR REPLACE rebuilds the Gold tables without their masking and row access policies. Rerun Prompt L1.7 (Step 8) afterwards to put them back.")
render_expected("3 Gold tables with COMMENTs on every column, DDL saved under sql/, and a fill-rate chart like the one below: a spring dip, a recovery over the summer, then a slide below 94% from August to 89.3% in November.")
st.image(str(Path(__file__).parent.parent / "static" / "fill_rate_by_month_2026.png"), caption="Network fill rate by month, 2026 (target 94%). Keystone Fleet Parts, Heartland and Lone Star are furthest below target in November.")
look("Prompt L1.3b", "Explore the Gold tables", """Read-only, don't change anything.

1. Show 5 rows from each Gold table and the COMMENT on each table
2. Where are we short? Since 2026-08-01, join FACT_ORDER_LINE_FILL to SILVER.DIM_PRODUCT and show
   short units and SHORT_VALUE by PRODUCT_LINE and SHORT_SHIP_REASON, biggest first,
   plus each product line's share of total short units
3. List the HIGH risk SKUs in SKU_STOCK_RISK with PRODUCT_LINE, weeks of cover, next promised date and supplier
4. Total PENALTY_EXPOSURE by month for 2026
5. List the files you saved in sql/ and show the skill checklist result

One sentence on what each result means for Mevotech.""")
render_expected("**Wheel Hub Assemblies** is at the top of the short-ship table by a wide margin (about half of all short units and two-thirds of short value since August), mostly **SUPPLIER_DELAY**. Almost every HIGH-risk SKU is a Wheel Hub part (MVT-HA-...) from **Pune Precision Bearings**, and penalty exposure climbs again from September.")
render_catch_up(CATCH_UP_3)
render_ui_path("Build Gold with the skill in Snowsight", f"""Use Prompt L1.3 with **one change at the start**: add **`@{WS}/AGENTS.md`**, so the first line reads:

`/mevotech-bi-standards @{WS}/AGENTS.md Build the Gold layer in MEVO_HOL.GOLD from MEVO_HOL.SILVER.`

Keep the rest of the prompt as it is. The DDL is saved to `{WS}/sql/` in your workspace, and the chart appears in the chat. **From Step 4 on, every prompt works as written in either surface.**""")

render_clue("<b>First evidence:</b> network fill rate has slid below 94% since August, to <b>about 92%</b>. One line, <b>Wheel Hub Assemblies</b>, accounts for about half of all short units, and most of those are <b>supplier delays</b> (look at question 2 of the output).", "~92%", "since Aug · target 94%")

# ---------------------------------------------------------------- Step 4
st.markdown("---")
render_step(4, "Create and test the semantic view (CoCo, then the UI)", 21)
based_on("sv", "agents")
story(
    """Gurvinder asked for **semantic views in more depth**. A table holds numbers but not their meaning, for example that *service level* means fill rate. A semantic view writes that meaning down once.""",
    """A semantic view is a layer on top of the Gold tables that stores four things:

| What it stores | Mevotech example |
|---|---|
| **Which tables connect** | Orders → customers, products, warehouses |
| **Business names for columns** | Product line, Region, Shipped quantity |
| **Metrics, defined once** | Fill rate = units shipped ÷ units ordered |
| **How people talk** | "Service level" = fill rate; approved example questions |

**Cortex Analyst** answers questions using only these approved definitions.""",
    """**Today:** *what's our fill rate this month?* gets three answers from three reports.
**After this step:** it gets **one answer**, in CoWork, the agent, dashboards and Power BI.
**So what:** change a definition once and every tool follows. **No more arguing over whose number is right.**""",
)

render_prompt("Prompt L1.4a", "Create the Semantic View", """/semantic-view Create (CREATE OR REPLACE) a semantic view
MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV for use with Cortex Analyst.

TABLES
- MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL
- MEVO_HOL.GOLD.CUSTOMER_MONTHLY_FILL
- MEVO_HOL.SILVER.DIM_CUSTOMER   (primary key CUSTOMER_ID)
- MEVO_HOL.SILVER.DIM_PRODUCT    (primary key SKU)
- MEVO_HOL.SILVER.DIM_WAREHOUSE  (primary key WAREHOUSE_ID)

RELATIONSHIPS (no join_type; left = fact / many side, right = dimension)
- FACT_ORDER_LINE_FILL.CUSTOMER_ID  -> DIM_CUSTOMER
- FACT_ORDER_LINE_FILL.SKU          -> DIM_PRODUCT
- FACT_ORDER_LINE_FILL.WAREHOUSE_ID -> DIM_WAREHOUSE
- CUSTOMER_MONTHLY_FILL.CUSTOMER_ID -> DIM_CUSTOMER

FACTS
ORDERED_QTY, SHIPPED_QTY, SHORT_QTY, ORDERED_VALUE, SHIPPED_REVENUE, SHORT_VALUE,
GROSS_MARGIN, UNIT_PRICE, UNIT_COST, PENALTY_EXPOSURE, UNITS_BELOW_TARGET

DIMENSIONS
ORDER_DATE, ORDER_MONTH, ORDER_TYPE, SHORT_SHIP_REASON, IS_SAME_DAY_SHIP,
CUSTOMER_NAME, CHANNEL, COUNTRY, REGION, IS_CONTRACTED, ACCOUNT_MANAGER,
SKU, PRODUCT_LINE, BRAND, VEHICLE_SEGMENT, SUPPLIER_NAME, SUPPLIER_COUNTRY, WAREHOUSE_NAME,
and from CUSTOMER_MONTHLY_FILL: its ORDER_MONTH and IS_BELOW_TARGET

METRICS
- FILL_RATE = SUM(SHIPPED_QTY) / SUM(ORDERED_QTY)
- SHORT_SHIPPED_UNITS, TOTAL_SALES = SUM(SHIPPED_REVENUE), GROSS_MARGIN_PCT
- SAME_DAY_SHIP_RATE, LOST_SALES_VALUE = SUM(SHORT_VALUE), ORDER_COUNT
- TOTAL_PENALTY_EXPOSURE = SUM(PENALTY_EXPOSURE) from CUSTOMER_MONTHLY_FILL
- CUSTOMERS_BELOW_TARGET

SYNONYMS
- fill rate: "fill %", "order fill", "service level"
- short-shipped units: "shorts", "backorders"
- shipped revenue: "sales", "net sales"
- customer: "account", "distributor";  product line: "category"

AI_SQL_GENERATION INSTRUCTION
Mevotech is a build-to-stock aftermarket parts manufacturer. Fill rate = units shipped /
units ordered, target 94%; contracted customers have their own CONTRACT_FILL_RATE_TARGET.
Always compute fill rate as a ratio of sums. "Today" is MAX(ORDER_DATE), so MTD and YTD
are relative to it, not CURRENT_DATE. Penalty exposure only applies to contracted
customers. Format fill rate as a percentage with one decimal.

Execute the SQL and confirm with DESCRIBE SEMANTIC VIEW.""")
look("Prompt L1.4a-view", "What's inside the semantic view?", """Read-only. Describe MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV as a table:
logical tables, relationships, metrics (with their expressions) and synonyms.

Then run this directly with SEMANTIC_VIEW():
FILL_RATE and TOTAL_SALES by PRODUCT_LINE, highest sales first.""")
render_expected("Wheel Hub Assemblies and Control Arms are the biggest lines (about $27M and $26M). Wheel Hub has the lowest fill rate, about 92.6%.")

render_prompt("Prompt L1.4b", "Test with Business Questions", """Ask Cortex Analyst these questions using MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV.
For each one, show the generated SQL and the result.

1. What is our fill rate month to date versus the 94% target?
2. Which contracted customers are below their contract target this month,
   and what is our total penalty exposure?
3. What are the top 5 SKUs by short-shipped units in the last 3 months,
   and which supplier makes each one?
4. Show total sales and fill rate by product line for 2026 year to date,
   compared to the same period in 2025.
5. Who are our top 10 customers by sales month to date and year to date?""")
render_expected("Analyst answers all five with the right SQL: fill rate is a ratio of sums, MTD is anchored to December 15, 2026 (the last order date), and a handful of contracted customers are below target this month.")

render_prompt("Prompt L1.4c", "Add Verified Queries", """Expand MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV.

1. Add 3 verified queries (a question plus its exact SQL). Write each with SEMANTIC_VIEW(),
   anchor "today" to MAX(ORDER_DATE), and run each one to prove it returns data:
   - "fill rate MTD vs target" (also mark it as an onboarding question)
   - "contracted customers below target this month with penalty exposure"
   - "top short-shipped SKUs by supplier last 3 months"

2. Add this rule to the END of the existing AI_SQL_GENERATION instruction (a view has only one):
   when a user asks "why" fill rate is low, break fill rate and short-shipped units down by
   SHORT_SHIP_REASON and PRODUCT_LINE.

Execute it, DESCRIBE it, and update the saved DDL in sql/.""")
render_expected("DESCRIBE shows 3 verified queries and the new rule. Each query returns data: fill rate MTD about **93.6%** (just under 94%), **about 5 contracted customers** below target with penalty exposure, and the top short-shipped SKUs are **all Wheel Hub parts (MVT-HA-...) from Pune Precision Bearings**.")
look("Prompt L1.4d", "Try to break it", """Ask Cortex Analyst on MEVO_FILL_RATE_SV, and show the SQL for each:

1. "What's our service level for TTX this year?"  (synonyms: service level, TTX brand)
2. "Why was fill rate low in November?"  (should use the new "why" instruction)
3. "What's the weather in Toronto?"  (should say it can't answer from this data)

Tell me which parts of the semantic view made each answer right or wrong.""")
st.markdown("""**:material/bug_report: Why we try to break it.** Finance will ask questions you didn't plan for, in their own words. Testing the awkward ones **before** you hand the view to the business shows you where it guesses, and every fix is a small edit to the view, not a rebuild. It's also how you build trust: you can tell Finance *"we tested it, here's what it handles, and here's what it refuses."*

**Typical result** (from the dry run): one wrong, one partly right, one correct.
- **TTX: wrong.** Analyst treated TTX as a *customer* (no match, empty answer). TTX is a **brand**, and the view never said so. *Lesson: the view only knows the words you give it.*
- **Why November: partly right.** The "why" rule fired and pointed at **Wheel Hub supplier delays and stockouts**, but gave no overall November number or comparison to October or 94%. *Lesson: instructions shape the answer; be specific about what a good answer includes.*
- **Weather: correct refusal.** It said it can't answer from this data. *Lesson: a good view says "I don't know" instead of making something up.*""")
with st.expander(":material/build: Optional: fix what broke (1 prompt, 2 min)"):
    render_prompt("Prompt L1.4d-fix", "Fix the Gaps You Found", """Update MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV (keep everything else the same):

1. On the BRAND dimension add synonyms "brand", "TTX" and a description saying brands
   include TTX. Add to the END of the AI_SQL_GENERATION instruction:
   "TTX is a brand (PRODUCT.BRAND = 'TTX'), not a customer."
2. Extend the "why" rule in the same instruction: also show the overall fill rate for the
   period, the prior month and the 94% target, and resolve a month name like "November"
   to the latest year in the data (from MAX(ORDER_DATE)), not a hard-coded year.
3. Add a verified query: "fill rate by brand this year".

Execute it, update the saved DDL in sql/, then re-ask the TTX and November questions
and show that both answers are now right.""")
    render_expected("TTX now filters on BRAND and returns a fill rate. The November answer leads with the overall November fill rate versus October and 94%, then the breakdown, with **Wheel Hub supplier delays** at the top.")
PBIT_URL = "https://github.com/sfc-gh-cwalker/coco-hol-mevotech/raw/main/workshop_guide/data/Mevotech_Fill_Rate.pbit"


def ui_shot(name, caption):
    p = Path(__file__).parent.parent / "static" / name
    if p.exists():
        st.image(str(p), caption=caption)


st.markdown("#### :material/web: Now see it in the Snowsight UI (about 8 min): work through A, then B, then C")
st.markdown("""CoCo built the semantic view as code. Analysts who don't use CoCo will work with it in **Snowsight**, so look at the same object in the UI, and then create one the UI way, **from a Power BI file**.""")


render_sub("A", "Open your view in Cortex Analyst and Semantic Studio")
st.markdown("""**Open MEVO_FILL_RATE_SV in Semantic Studio**
1. In Snowsight's left navigation, open **AI & ML**, then **Cortex Analyst**.
2. On the **Semantic views** tab, find **MEVO_FILL_RATE_SV** (database **MEVO_HOL**, schema **ANALYTICS**) and click it. If the list is long, filter or search for `MEVO_FILL_RATE_SV`, or pick **MEVO_HOL.ANALYTICS** in the database and schema selector.
3. When asked, choose **My Workspace** and click **Open**. Snowsight creates a linked `.sv.yaml` file in your workspace.""")
c1, c2 = st.columns(2)
with c1:
    ui_shot("sv_aiml_menu_cortex_analyst.png", "AI & ML, then Cortex Analyst")
with c2:
    ui_shot("sv_open_in_workspaces.png", "Open the semantic view in My Workspace")
st.markdown("""**Look around (3 min)**
- **Visual** tab: the description, custom instructions (your AI_SQL_GENERATION text), logical tables, dimensions, facts and metrics. Click a metric to see its expression.
- **YAML** tab: the same view as code. This is what CoCo wrote. **Diagram** tab: the relationships as a picture.
- **Suggestions** (right panel): Cortex Analyst proposes new metrics, filters and a Cortex Search service for better filter matching. Review one, but don't apply it yet.
- **Playground**: ask *What is our fill rate month to date vs target?* and expand the answer to see the SQL.
- The bottom bar should say **Valid semantic view**. **Deploy** pushes YAML edits back to the Snowflake object.""")
ui_shot("sv_studio_visual_editor.png", "Semantic Studio: Visual editor with Suggestions on the right")

render_sub("B", "Create a second semantic view from a Power BI file (Autopilot)")
_PBIT = Path(__file__).parent.parent / "data" / "Mevotech_Fill_Rate.pbit"
if _PBIT.exists():
    st.download_button(":material/download: Download Mevotech_Fill_Rate.pbit", _PBIT.read_bytes(),
                       file_name="Mevotech_Fill_Rate.pbit", mime="application/octet-stream", type="primary")
st.markdown(f"""Most BI teams already have their metrics defined in **Power BI**. Autopilot reads a Power BI file and turns its **tables, relationships and DAX measures** into a semantic view, so you don't redefine them by hand.

**1. Download the sample Power BI template**
- Click **Download Mevotech_Fill_Rate.pbit** (the blue button above). It saves the file to your Downloads folder. It's a template with **no data**: just a model pointing at MEVO_HOL Gold and Silver tables, with 3 relationships and 10 DAX measures (Fill Rate, Total Sales, Lost Sales, Penalty Exposure and more).

**2. Start Autopilot**
- In **Workspaces**, click **+ Add new**, then **Semantic view**. A new file opens called `Untitled.sv.yaml`: rename it to **`MEVO_FILL_RATE_PBI_SV.sv.yaml`** (right-click the file in the file list, **Rename**), so it matches the view you're about to create.
- Choose **Create with Autopilot**. On **Provide context**, choose **Power BI**.

**3. Upload the file**
- Click the **Upload file** tab, then drag in `Mevotech_Fill_Rate.pbit` (or click **Browse**).
- Leave **Add sample values** and **Add descriptions** ticked: sample values help Cortex Analyst match filters, and AI writes descriptions for every table and column. Click **Next**.

**4. Name it, choose where to store it, and deploy**
- **Name:** keep the default, `MEVO_FILL_RATE_PBI_SV` (it comes from the file). Leave **Target name** as `default`.
- Click **Select database and schema** and choose **MEVO_HOL**, then **ANALYTICS**.
- Click **Deploy**. Autopilot converts the model and opens the new view in Semantic Studio, usually within a minute.""".replace("{{PBIT_URL}}", PBIT_URL))
c1, c2 = st.columns(2)
with c1:
    ui_shot("sv_add_new_options.png", "+ Add new, then Semantic view, then Create with Autopilot")
with c2:
    ui_shot("sv_autopilot_powerbi_upload.png", "Power BI, then Upload file")
c1, c2 = st.columns(2)
with c1:
    ui_shot("sv_pbi_uploaded_options.png", "File uploaded: keep Add sample values and Add descriptions ticked")
with c2:
    ui_shot("sv_pbi_name_location.png", "Name MEVO_FILL_RATE_PBI_SV, store in MEVO_HOL.ANALYTICS, then Deploy")
st.markdown("""**5. Look at what Autopilot built**
- **Logical tables:** the 4 tables from the Power BI model, each with an AI-written description.
- **Relationships:** the 3 Power BI relationships, fact to dimension (check the **Diagram** tab).
- **Metrics:** 9 of the 10 DAX measures. Open **FACT_ORDER_LINE_FILL**, then **Metrics**: `DIVIDE(SUM(...), SUM(...))` became a SQL ratio with divide-by-zero handling.
- **Suggestions** (right panel): Autopilot proposes about 20 more metrics, filters and a Cortex Search service for smarter filter matching.
- The bottom bar says **Valid semantic view**.""")
ui_shot("sv_pbi_result.png", "The new MEVO_FILL_RATE_PBI_SV in Semantic Studio, with Suggestions")
render_expected("4 tables, 3 relationships and **9 metrics** from the DAX measures. Three things to notice: **Sales YTD is missing**, because TOTALYTD is DAX time intelligence with no SQL equivalent; **Gross Margin %** and **Penalty Exposure** were renamed `GROSS_MARGIN_METRIC_1` and `PENALTY_EXPOSURE_METRIC_1`, because a column already had that name; and there are **no synonyms or custom instructions**, because Power BI doesn't have them.")
st.markdown("""**6. Ask it a question in the Playground**
Still in Semantic Studio on **MEVO_FILL_RATE_PBI_SV**, open the **Playground** and type:""")
st.code("Show fill rate and total sales by product line, highest sales first. Which product line has the lowest fill rate?", language="text", wrap_lines=True)
st.markdown("Expand the answer to see the SQL: it uses the metrics that came from Finance's DAX measures.")
render_expected("**Wheel Hub Assemblies** at the top: the biggest line (about **$27.6M**) with the **lowest fill rate (about 92.6%)**. These are **the same numbers your CoCo-built view gave** in Prompt L1.4a-view. Finance's Power BI logic and the BI team's model agree.")
render_troubleshoot([
    ("Tables not imported / UNBOUND_PARAMETERS or MISSING_IN_SNOWFLAKE", "The template points at MEVO_HOL.GOLD and MEVO_HOL.SILVER. Check those tables exist (Lab 1 Steps 0 and 3) and that your role is ACCOUNTADMIN."),
    ("Deploy is greyed out", "Choose the database and schema first (MEVO_HOL, ANALYTICS)."),
    ("No Power BI option", "Make sure you chose **Create with Autopilot**, not Start blank."),
])
look("Prompt L1.4e", "Compare the Power BI view with yours", """Read-only. Compare MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_PBI_SV (made by Autopilot from Power BI)
with MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV (made by CoCo) in a table:
tables, relationships, metrics (name and expression), synonyms, custom instructions.

Then ask Cortex Analyst the same question on both, showing the SQL:
"What is our fill rate and penalty exposure by region for November 2026?"

Tell me what the Power BI version is missing, and 3 things I should add in Semantic Studio.""")
st.caption(":material/menu_book: Docs: [Semantic View Autopilot](https://docs.snowflake.com/en/user-guide/views-semantic/autopilot) · [Power BI ingestion](https://docs.snowflake.com/en/user-guide/views-semantic/power-bi-ingestion)")

render_sub("C", "The other ways to create a semantic view")
st.markdown("""**+ Add new, then Semantic view** offers four starting points:

| Option | When to use it |
|---|---|
| **Create with CoCo** (recommended) | Describe the data in plain English; CoCo finds the tables and writes the YAML. What you did in Prompt L1.4a. |
| **Create with Autopilot** | A step-by-step wizard: pick tables and columns, add example SQL queries, or upload a **Tableau**, **Power BI** or YAML file. Autopilot adds sample values, descriptions and keys from metadata and **query history**. |
| **Start blank** | Paste or write YAML yourself. |
| **Compose from existing semantic view** | Reuse governed dimensions, facts and metrics from a view another team already owns. |

**Try it (optional):** **Create with Autopilot**, skip the file, pick `MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL` and `MEVO_HOL.SILVER.DIM_PRODUCT`, and select the columns. Compare what it guesses with your CoCo-built view.""")

render_explanation("Semantic views in more depth (what the team asked for)", """
#### What makes the answers accurate

You built all four of these in this step:

| You add… | So that… | In your view |
|---|---|---|
| **Business names for columns** | Analyst only uses columns BI approved | Product line, Region, Shipped quantity |
| **Metrics** | A number is calculated one way, everywhere | Fill rate = units shipped ÷ units ordered |
| **Synonyms and instructions** | It understands how people actually talk | "Service level" = fill rate; "today" = the last order date |
| **Verified queries** | Key questions always get the approved answer | "Fill rate MTD vs target" |

#### What a semantic view won't do

- **Fix bad data.** If Gold is wrong, the answer is wrong. Clean data comes first.
- **Cover everything in one view.** Keep one view per business area (here, fill rate). Huge views get slower and less accurate.
- **Join any way you like.** Joins go one direction: from the detail table (orders) to the lookup tables (customers, products, warehouses).

#### Don't start from scratch

**Autopilot** drafts a view for you from what you already have, like a Power BI file (you did this in part B) or past queries. Let it draft, then check and tidy it using the four parts above.
""")
render_catch_up(CATCH_UP_4)

render_clue("<b>Narrowing it down:</b> Wheel Hub Assemblies is the largest line (about $27.6M) <b>and</b> the lowest fill rate (about 92.6%). And Finance's Power BI logic gives the same numbers as the BI model, so nobody can argue about the figure.", "92.6%", "Wheel Hub fill rate")

# ---------------------------------------------------------------- Step 5
st.markdown("---")
render_step(5, "Search over contracts and case notes", 6)
based_on("supply", "rag")
story(
    """Numbers show **what** happened. The **why** is in documents: contracts, short-ship case notes and supplier delay reports.""",
    """- The 85 documents go into one searchable table.
- **Cortex Search** finds matches by meaning *and* by exact words, like a part number or customer name.
- You can filter, for example *only Keystone's contracts*, and new documents are picked up automatically.""",
    """**Today:** finding *what did we promise Keystone?* means digging through SharePoint and email.
**After this step:** you ask, and get the actual contract clause back in seconds.
**So what:** the agent (next step) can explain **why** a customer is short, not just by how much.""",
)

with st.container(border=True):
    st.markdown("""#### :material/search: What is Cortex Search?

**What it is.** Snowflake's built-in search engine for text. You point it at a column of documents, and it builds a search index that stays inside Snowflake, under your roles. There's no separate search tool to buy, host or secure.

**What it does.**
- **Finds by meaning, not just exact words.** Search *"hub assembly held at port"* and it also finds a report that says *"delayed in customs"*, even though the words differ.
- **Still matches exact terms.** Part numbers like `MVT-HA-1008`, order numbers and customer names come back exactly.
- **Filters before it searches.** For example *only contracts* or *only Keystone*, using the columns you list as **attributes**.
- **Keeps itself up to date.** New case notes are picked up automatically (here, within an hour).

**Why it matters in this lab.**

| | Cortex Analyst (Step 4) | Cortex Search (this step) |
|---|---|---|
| Works on | Tables of numbers | Documents and text |
| Answers | **What** happened: fill rate, sales, penalties | **Why** it happened: the contract clause, the case note, the supplier report |
| Mevotech example | *"Keystone is below its contract fill-rate target this month"* | *"Keystone's contract sets that target and a penalty; the case notes and Pune Precision Bearings' delay reports explain the shortfall"* |

In Step 6 the agent uses **both**, so one question gets the number **and** the reason, with the source document cited. Search is also what stops the agent guessing at reasons: it answers from Mevotech's own documents, not from general knowledge.""")

render_prompt("Prompt L1.5", "Create the Cortex Search Service", """In MEVO_HOL.ANALYTICS:

1. CREATE OR REPLACE TABLE MEVO_KNOWLEDGE_BASE
   Columns: DOC_ID, DOC_TYPE, CONTENT, METADATA_CATEGORY, METADATA_PRIORITY,
   CUSTOMER_ID, DOC_DATE. Union of:
   - BRONZE.CUSTOMER_CONTRACTS      -> DOC_TYPE 'CONTRACT'
   - BRONZE.SHORT_SHIP_CASE_NOTES   -> DOC_TYPE 'CASE_NOTE',
     CONTENT = 'SKU ' || SKU || ' order ' || ORDER_ID || ': ' || CASE_NOTE
   - BRONZE.SUPPLIER_DELAY_REPORTS  -> DOC_TYPE 'SUPPLIER_REPORT', CONTENT = REPORT_TEXT

2. CREATE OR REPLACE CORTEX SEARCH SERVICE MEVO_KNOWLEDGE_SEARCH
   - ON content
   - ATTRIBUTES metadata_category, metadata_priority, doc_type, customer_id
   - WAREHOUSE = MEVO_WH, TARGET_LAG = '1 hour'
   - EMBEDDING_MODEL = 'snowflake-arctic-embed-l-v2.0'

3. Test with SEARCH_PREVIEW, top 3 results each:
   - "hub assembly shipment held at port supplier delay"
   - "fill rate penalty credit below target", filtered to doc_type = 'CONTRACT'""")
render_expected("85 documents indexed. The first search returns Pune Precision Bearings delay reports and hub-assembly case notes; the second returns contract penalty clauses.")
look("Prompt L1.5b", "Read the documents", """Read-only.

1. Count MEVO_KNOWLEDGE_BASE by DOC_TYPE
2. Search MEVO_KNOWLEDGE_SEARCH for "allocation policy who gets stock first when we are short"
   and show the full text of the top result
3. Search for anything about customer Keystone Fleet Parts (filter on its CUSTOMER_ID)
   and summarise what we've promised them in 3 bullets""")
render_whats_happening("Building the index takes a minute or two. Use the time to look at the panel above: Search finds documents by **meaning and by exact words** (like a part number), and can **filter first** by customer or document type.")
render_catch_up(CATCH_UP_5)

render_clue("<b>The why, in the documents:</b> supplier delay reports from <b>Pune Precision Bearings</b> (hub assemblies held at port) and case notes about stockouts. Pune supplies the Wheel Hub parts behind <b>almost half of all short units</b>. Numbers told us <i>what</i>; documents tell us <i>why</i>.", "~½", "of shorts trace to Pune", "📄")

# ---------------------------------------------------------------- Step 6
st.markdown("---")
render_step(6, "Build and test the agent", 7)
based_on("agents")
story(
    """People don't want one tool for numbers and another for documents. They want one assistant that answers **what happened, why, and what to do**.""",
    """- A **Cortex Agent** picks the right tool for each question: the semantic views for numbers, Search for documents, and a chart when it helps.
- It has **both semantic views** from Step 4: the CoCo one by default, and the Power BI one when you ask for *Power BI definitions* or a cross-check.
- Its instructions hold Mevotech's rules: compare to 94%, look for the reason, lead with the answer.""",
    """**Today:** *why is Keystone below target?* takes a report, a few emails and a meeting.
**After this step:** one question gets the number, the reason and the source document.
**So what:** BI builds the assistant **once**, and it can prove the new model matches Finance's Power BI numbers.""",
)

render_prompt("Prompt L1.6a", "Create the Cortex Agent", """Create (CREATE OR REPLACE) a Cortex Agent MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT.
- Display name: "Mevotech Fill Rate Assistant"
- Orchestration model: claude-sonnet-4-5 (set it explicitly; don't use auto,
  which can pick a much more expensive model and use up the trial's AI credits)

TOOLS
1. fill_rate_analyst: Cortex Analyst on MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV
   Description: "BI team semantic view (built with CoCo). DEFAULT for fill rate, sales,
   short-shipped units, penalty exposure, MTD/YTD, customers below target."
2. powerbi_finance_analyst: Cortex Analyst on MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_PBI_SV
   Description: "Semantic view imported from the Finance Power BI report. Use only when
   the user asks for the Power BI / finance-report definitions, or to cross-check a number.
   No YTD metric."
   (If MEVO_FILL_RATE_PBI_SV doesn't exist, leave this tool out.)
3. knowledge_search: Cortex Search on MEVO_HOL.ANALYTICS.MEVO_KNOWLEDGE_SEARCH
   (search_service, id_column DOC_ID, title_column DOC_TYPE; contract terms,
   allocation policy, case notes, supplier delay reports)
4. data_to_chart
Both Analyst tools run on warehouse MEVO_WH.

INSTRUCTIONS
- Mevotech is a build-to-stock aftermarket steering, suspension and driveline parts
  manufacturer (brands TTX, Supreme, Original Grade)
- Fill rate target is 94%; contracted customers have their own target and penalty rate
- Always state fill rate vs target
- When explaining a low fill rate, check both the numbers (by reason, product line,
  supplier) and the documents
- Lead with the answer in one sentence, then supporting numbers; flag red items clearly
- Results are filtered by the user's role (row access and masking policies). If a region
  is missing or margin/cost is NULL, say "your role can't see this" - never call it a
  data-loading problem
- Use fill_rate_analyst by default; use powerbi_finance_analyst only for Power BI
  definitions or cross-checks, and say which model the numbers came from

Include 4 sample questions spanning both tools. Execute and show confirmation.""")

st.markdown("""**Test it in the Snowsight UI (no CoCo credits needed)**
1. In Snowsight's left navigation, open **AI & ML**, then **Agents**.
2. Click **MEVO_FILL_RATE_AGENT**, then the **Preview** tab.
3. **You don't need to publish.** Prompt L1.6a already created **Version 1**, which is what CoWork uses. If the page shows *Draft* or *Unpublished changes*, that's just the UI's working copy. Only click **Publish** if you changed the agent in the UI: it makes **Version 2** and, with **Use this version** ticked, CoWork switches to it.
4. Paste each question below into **Enter a message to test your agent**. Click **New thread** between questions.
5. Click **Show inspector** (or **Show Traces**) to see which tools the agent used for each answer.""")
c1, c2 = st.columns([1, 3])
with c1:
    ui_shot("agent_list.png", "AI & ML, then Agents")
with c2:
    ui_shot("agent_preview.png", "The agent's Preview tab: sample questions, the message box, Show inspector, and Publish (top right)")
for q in [
    "What is our fill rate month to date, and which 3 customers are furthest below their target?",
    "Why is Keystone Fleet Parts below target, and what does their contract say happens if this continues?",
    "Which SKUs are at high stock risk, and what have the suppliers told us about when stock will arrive?",
    "Using the Power BI definitions, what were total sales and lost sales by product line for 2026? Does the fill rate match the BI model?",
    "What would our fill rate be since August if Wheel Hub stockouts and supplier delays were fixed, and how much lost sales is that?",
    "What is our total contract penalty exposure from August to November, and how many contracted customers does it cover?",
]:
    st.code(q, language="text", wrap_lines=True)
with st.expander(":material/smart_toy: Prefer to test from CoCo instead? (uses AI credits)"):
    render_prompt("Prompt L1.6b", "Test the Agent from CoCo", """Test MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT with the 4 questions on the lab page.

How: use ONLY your SQL tool. For each question run SNOWFLAKE.CORTEX.DATA_AGENT_RUN
('MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT', <request JSON with the question>), one at a time.
Don't load the chat-with-agent skill, write scripts, use Python or uv, or call the REST API.

For each, show the answer and which tools the agent used.""")
render_expected("Question 1 uses fill_rate_analyst only. Question 4 uses **both** Analyst tools and confirms the Power BI and CoCo views match to the cent (2026: about $38.5M sales, $3.1M lost sales, Wheel Hub lowest). Questions 2 and 3 use Analyst plus Search: Keystone has been 82 to 86% for four months, mostly stockouts on Wheel Hub Assemblies, and the contract's 4% penalty credit applies. Question 5: about **95%** fill rate since August if Wheel Hub stockouts and supplier delays were fixed, worth **about $1M** in lost sales. Question 6: about **$152K** of penalty exposure across **9 contracted customers**. In question 3, about **half of the HIGH-risk SKUs** have no PO arriving in time.")
look("Prompt L1.6c", "Look inside the agent", """Read-only. DESCRIBE AGENT MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT and show me,
as a short table: its tools, the resource each tool uses, its instructions and sample questions.

Then ask it one follow-up: "Draft a 3-line email to Keystone's account manager
explaining the shortfall and what we're doing about it.\"""")
render_catch_up(CATCH_UP_6)
render_explanation("How agent evaluations work (from the quickstart)", "The quickstart also runs **agent evaluations**: a set of questions with expected answers, scored for correctness. That's how you'd prove the agent is ready before giving it to Finance. Add it as a stretch goal or a follow-up session.")

render_clue("<b>What it's worth, and who it hurts:</b> fixing Wheel Hub stockouts and supplier delays would lift fill rate since August to <b>about 95%</b> and recover <b>about $1M</b> in lost sales. <b>$152K</b> of contract penalty exposure (Aug to Nov) sits with <b>9 contracted customers</b>, led by <b>Keystone Fleet Parts</b> at 82 to 86% for four months. And <b>half of the HIGH-risk SKUs</b> have no purchase order arriving before they run out.", "~95%", "if Wheel Hub is fixed")

# ---------------------------------------------------------------- Step 7: CoWork
st.markdown("---")
render_step(7, "Ask CoWork about your data", 8)
based_on("agents", "supply")
story(
    """This is Gurvinder's **#1 ask: CoWork for Finance and Supply Chain**. Until now BI was building. This is what the business sees.""",
    """- **CoWork** is Snowflake's chat app for business users, in the browser or on mobile.
- Pick **Mevotech Fill Rate Assistant** and ask in plain English. It uses the agent from Step 6.
- Every answer shows its working: the chart, the SQL and the documents it used.""",
    """**Today:** a question for BI means a ticket and a wait.
**After this step:** a planner asks *who's below target and why?* at 8 AM and gets the answer.
**So what:** Finance and Supply Chain **self-serve**, and BI still owns every definition.""",
)

st.markdown("#### :material/login: Open CoWork (2 min)")
c1, c2, c3 = st.columns(3)
with c1.container(border=True):
    st.markdown("""**1. Enable CoWork**

In Snowsight, open **AI & ML**, then **CoWork Admin**. In a new trial you'll see *Enable CoWork to get started*: click **Enable CoWork**.

Already enabled? Open **AI & ML**, then **Snowflake CoWork** instead.""")
    ui_shot("cowork_enable.png", "CoWork Admin: click Enable CoWork")
with c2.container(border=True):
    st.markdown("""**2. Sign in again** :red-badge[Don't miss this]

CoWork opens in a **new browser tab** and asks you to **sign in to Snowflake again**. This is expected: CoWork is its own app.

Use the **same username and password** as your trial (the URL shows your account, for example *el12049.east-us.azure*).""")
    ui_shot("cowork_signin.png", "New tab: sign in with your trial username and password")
with c3.container(border=True):
    st.markdown("""**3. You land in CoWork**

You'll see *What insights can I help with?* Choose **Mevotech Fill Rate Assistant** in the agent picker, then ask. (If there's no picker, see step 4 below.)

If you see **Mevotech Fill Rate Assistant** under the question box, click it to see its **sample questions**. If it isn't listed, see step 4 below.""")
    ui_shot("cowork_landing.png", "The CoWork landing page with your agent and its sample questions")
st.markdown("""**4. Pick your agent (and run L1.6d only if you need to)**

Trial accounts set CoWork up in one of two ways. Check which one you have:

| What you see in CoWork | What to do |
|---|---|
| An **agent picker** (under the question box, or the **+** / agent menu) that lists **Mevotech Fill Rate Assistant** | **Pick it** and start asking. Skip Prompt L1.6d. |
| **No agent picker**, a *Default* profile name under your user name, or answers that don't come from Mevotech Fill Rate Assistant | Your account uses a **profile**: a router that only reaches agents listed in it, and yours isn't listed yet. Run **Prompt L1.6d** below, then start a new chat. |""")
with st.expander(":material/build: Prompt L1.6d: add the agent to the CoWork profile (only for the second case)"):
    st.caption(":material/verified: **Safe to rerun.** It keeps every agent already in the profile (shared demo accounts can have dozens) and only adds yours if it's missing.")
    render_prompt("Prompt L1.6d", "Make the Agent Available in CoWork", """Make MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT available in Snowflake CoWork.
    Use role ACCOUNTADMIN. Safe to rerun.
    
    1. Run SHOW SNOWFLAKE INTELLIGENCES and SHOW AGENTS IN SNOWFLAKE INTELLIGENCE <that object>.
    
    2. If a profile exists (an agent with an agent_router tool, usually
       SNOWFLAKE_INTELLIGENCE.PROFILES.DEFAULT_PROFILE):
       - DESCRIBE AGENT it and keep its current spec (models, tools, mcp_config)
       - ALTER AGENT ... MODIFY LIVE VERSION SET SPECIFICATION with the same spec, plus
         MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT in tool_resources.router.subagents
         (keep any subagents already there), with the description:
         "Mevotech Fill Rate Assistant: fill rate vs target, sales, lost sales, margin,
         penalty exposure, customers below target, stock risk, forecast, contracts,
         allocation policy, case notes and supplier delay reports."
       If there is no profile: ALTER SNOWFLAKE INTELLIGENCE <object> ADD AGENT
       MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT.
    
    3. Grant USAGE to PUBLIC on: database SNOWFLAKE_INTELLIGENCE, schema
       SNOWFLAKE_INTELLIGENCE.PROFILES, the profile agent, and the CoWork object.
    
    4. Test: run the profile with SNOWFLAKE.CORTEX.DATA_AGENT_RUN on
       "What is our fill rate month to date versus target?" and show which agent answered.""")
    render_expected("The profile's router sends the test question to **Mevotech Fill Rate Assistant**, which answers 93.6% MTD vs the 94% target.")
    st.caption("Docs: [Set up profile routing](https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-cowork/set-up-cowork-profile-routing)")

st.warning(":material/lock: **CoWork asks you to sign in again in a new tab.** Use your trial's username and password. If you see a different account, check the URL contains your account (for example *east-us.azure*) and sign out and back in.")
st.markdown("**Ask the questions below.** Click a sample question to start, or type your own. After each answer, expand the response to see **which tool it used**: Analyst SQL from either semantic view, or Search citations.")

c1, c2 = st.columns(2)
with c1.container(border=True):
    st.markdown("""**:material/payments: Finance questions (Analyst)**
- *Who are our top 10 customers by sales month to date and year to date?*
- *What's our total penalty exposure this month, and which contracted customers drive it?*
- *Show sales and gross margin by product line for 2026 YTD vs 2025, as a chart.*
- *Using the Power BI definitions, what were lost sales by product line this year? Does it match the BI model?* (uses both semantic views)""")
with c2.container(border=True):
    st.markdown("""**:material/local_shipping: Supply Chain questions (Analyst + Search)**
- *Why is Keystone Fleet Parts below target, and what does their contract say?*
- *Which high-risk SKUs come from Indian suppliers, and what have suppliers said about arrival dates?*
- *What does our allocation policy say about who gets stock first when we're short?*""")
render_expected("Finance questions return tables and charts from the semantic view. The Keystone and allocation questions come back with **citations** to contract and case-note documents from Cortex Search.")
render_troubleshoot([
    ("CoWork keeps asking me to sign in, or shows a different account", "Sign in with your **trial** username and password (not your work SSO). Check the tab's URL contains your trial account, for example el12049.east-us.azure."),
    ("*Enable CoWork* button is greyed out", "Switch your role to **ACCOUNTADMIN** (top left of Snowsight) and refresh."),
    ("CoWork shows no agents for any user, or the answer says no agent can help", "Enable CoWork created an empty Default profile. Run **Prompt L1.6d**, then refresh CoWork."),
    ("The agent isn't in the CoWork picker", "Check your role (top left) is ACCOUNTADMIN, then refresh. Rerun Prompt L1.6a if SHOW AGENTS IN SCHEMA MEVO_HOL.ANALYTICS is empty."),
    ("Model or region error in CoWork", "Run ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION'; as ACCOUNTADMIN (it's in Prompt L1.0b)."),
])
render_catch_up(CATCH_UP_6)

render_clue("<b>The business can ask for itself:</b> Finance and Supply Chain get the same answer in CoWork, with no BI ticket and no Excel export.", "", "", "💬")

# ---------------------------------------------------------------- Step 8
st.markdown("---")
render_step(8, "Governance: same question, two roles, in CoWork", 7)
based_on("zero")
story(
    """Gurvinder's condition for CoWork: **limited access, with BI in control**. Supply Chain shouldn't see margin, and a regional team should only see its own customers.""",
    """- **Hide columns by role:** only Finance sees unit cost and gross margin; everyone else sees a blank.
- **Hide rows by role:** Supply Chain sees Canadian customers only.
- The rules sit **on the data itself**, so CoWork, the agent and the dashboard all follow them automatically.""",
    """**Today:** each team needs its own report to keep sensitive numbers private.
**After this step:** one assistant serves everyone, and each person sees only what they're allowed to.
**So what:** roll CoWork out wider **without new reports or new risk**.""",
)

render_prompt("Prompt L1.7", "Masking + Row Access by Persona", """Set up governance in MEVO_HOL for two business personas.

SAFE TO RERUN
- First detach existing policies if present: ALTER TABLE ... MODIFY COLUMN ... UNSET
  MASKING POLICY on each masked column, and ALTER TABLE ... DROP ALL ROW ACCESS POLICIES
- Then CREATE OR REPLACE the policies and attach them again
- CREATE ROLE IF NOT EXISTS; CREATE OR REPLACE TABLE for REGION_ACCESS

1. ROLES: MEVO_FINANCE and MEVO_SUPPLY_CHAIN, both granted to my current user.
   Grant both:
   - USAGE on warehouse MEVO_WH, database MEVO_HOL, schemas SILVER, GOLD, ANALYTICS
   - SELECT on all tables in SILVER and GOLD
   - SELECT on semantic views ANALYTICS.MEVO_FILL_RATE_SV and ANALYTICS.MEVO_FILL_RATE_PBI_SV
     (skip the PBI one if it doesn't exist)
   - USAGE on search service ANALYTICS.MEVO_KNOWLEDGE_SEARCH
   - USAGE on agent ANALYTICS.MEVO_FILL_RATE_AGENT
   - database role SNOWFLAKE.CORTEX_USER

2. MASKING: policy ANALYTICS.MASK_COST_MARGIN (NUMBER)
   - real value only when CURRENT_ROLE() IN ('ACCOUNTADMIN', 'MEVO_FINANCE'), else NULL
   - apply to UNIT_COST and GROSS_MARGIN in GOLD.FACT_ORDER_LINE_FILL,
     and UNIT_COST in SILVER.DIM_PRODUCT

3. ROW ACCESS:
   - table ANALYTICS.REGION_ACCESS (ROLE_NAME, REGION) with ('MEVO_SUPPLY_CHAIN', 'Canada')
   - policy ANALYTICS.RAP_CUSTOMER_REGION on CUSTOMER_ID: all rows for ACCOUNTADMIN and
     MEVO_FINANCE; otherwise only customers whose DIM_CUSTOMER.REGION matches
     REGION_ACCESS for CURRENT_ROLE()
   - apply to CUSTOMER_ID on GOLD.FACT_ORDER_LINE_FILL and GOLD.CUSTOMER_MONTHLY_FILL

4. PERSONA USERS for the CoWork demo (CoWork uses each user's DEFAULT role, and you
   can't switch roles inside CoWork):
   - CREATE USER IF NOT EXISTS MEVO_FIN_ANALYST, password 'MevoFinanceLab2026x',
     MUST_CHANGE_PASSWORD = FALSE, DEFAULT_ROLE = MEVO_FINANCE,
     DEFAULT_WAREHOUSE = MEVO_WH, DISPLAY_NAME 'Finance Analyst (demo)'
   - CREATE USER IF NOT EXISTS MEVO_SC_PLANNER, password 'MevoSupplyLab2026x',
     MUST_CHANGE_PASSWORD = FALSE, DEFAULT_ROLE = MEVO_SUPPLY_CHAIN,
     DEFAULT_WAREHOUSE = MEVO_WH, DISPLAY_NAME 'Supply Chain Planner (demo)'
   - grant MEVO_FINANCE to MEVO_FIN_ANALYST and MEVO_SUPPLY_CHAIN to MEVO_SC_PLANNER
   - if SHOW SNOWFLAKE INTELLIGENCES returns an object, GRANT USAGE on it to both roles
     (the agent itself reaches CoWork through the Default profile: Prompt L1.6d)

5. PROVE IT: fill rate, total sales and gross margin by REGION for 2026, run with
   EXECUTE USING POLICY_CONTEXT(CURRENT_ROLE => 'MEVO_FINANCE') and then
   'MEVO_SUPPLY_CHAIN'. Show both results side by side.

Execute all SQL.""")
render_expected("Finance sees US and Canada with gross margin. Supply Chain sees Canada only, with gross margin blank.")
look("Prompt L1.7b", "Where are the policies?", """Read-only. List every masking and row access policy in MEVO_HOL, which table and column
each one is attached to (use POLICY_REFERENCES), and what each role sees.
Then explain in 3 bullets how an auditor would check who can see margin.""")
render_catch_up(CATCH_UP_7)

st.markdown("#### :material/visibility_lock: The redacted-answer moment: same question, different roles, in CoWork")
st.markdown("CoWork runs every query **as you, with your current role**, so the masking and row access policies apply automatically. Switch the role in CoWork's settings and ask the same question again.")

c1, c2, c3 = st.columns(3)
with c1.container(border=True):
    st.markdown("""**1. Switch to Finance**

In CoWork, open **Settings** (your name, bottom left) and change the **role** to **MEVO_FINANCE**.""")
with c2.container(border=True):
    st.markdown("""**2. Start a NEW chat and ask** :red-badge[New chat]

Click **New chat**, then ask:

*What were total sales, gross margin and fill rate by region for 2026?*""")
with c3.container(border=True):
    st.markdown("""**3. Switch to Supply Chain, NEW chat, same question**

Change the role to **MEVO_SUPPLY_CHAIN**, click **New chat**, and ask **exactly the same question**.""")
st.warning(":material/chat_add_on: **Always start a new chat after you change role.** A chat keeps the role it started with, so asking again in the same chat shows the same data. A new chat picks up the new role.")

render_expected("**MEVO_FINANCE:** about $38.5M sales and $15.4M gross margin (about 40%), US 92.7% and Canada 93.2% fill rate. **MEVO_SUPPLY_CHAIN:** Canada only, about $6.4M sales and 93.2% fill rate, and margin isn't visible to this role. Same agent, same question, different answers, and nobody built a second report.")

with st.expander(":material/splitscreen: Optional: show both answers side by side, as two real users"):
    st.markdown("""Prompt L1.7 also created two persona users whose **default role** is set, so they land in CoWork already in the right role. Use two browser windows to show both answers at once.

| Persona | Username | Password | Default role |
|---|---|---|---|
| :blue-badge[Finance] Finance Analyst | `MEVO_FIN_ANALYST` | `MevoFinanceLab2026x` | MEVO_FINANCE |
| :orange-badge[Supply Chain] Supply Chain Planner | `MEVO_SC_PLANNER` | `MevoSupplyLab2026x` | MEVO_SUPPLY_CHAIN |

1. **Window 1:** a private / incognito window (Ctrl+Shift+N or Cmd+Shift+N). Go to **ai.snowflake.com**, enter your account identifier, and sign in as **MEVO_FIN_ANALYST**.
2. **Window 2:** a **different browser** (or a guest profile), so the sign-ins don't share a session. Sign in as **MEVO_SC_PLANNER**.
3. Ask the same question in both, and put the windows side by side.""")
    st.caption(":material/key: Lab-only demo passwords in your own trial account. In a real account, users sign in with SSO and their default role comes from your identity provider.")
render_troubleshoot([
    ("The persona users can't sign in", "Rerun Prompt L1.7 (it creates the users). Use the username in capitals and the password exactly as shown."),
    ("The persona user sees no agents", "Run **Prompt L1.6d** (adds the agent to the CoWork Default profile and grants PUBLIC access), then sign out and back in."),
    ("The answer didn't change after switching role", "Start a **New chat** after changing the role. An existing chat keeps the role it started with."),
    ("MEVO_FINANCE or MEVO_SUPPLY_CHAIN isn't in the role list", "Rerun Prompt L1.7: it grants both roles to your user."),
    ("Side-by-side: both windows show the same answer", "The second window reused the first sign-in. Use a different browser or a guest profile, not just a new tab."),
    ("The Supply Chain answer says US data is 'missing'", "Rerun Prompt L1.6a so the agent gets the instruction to explain role-filtered results."),
])
with st.expander(":material/co_present: Facilitator option: one screen, no second sign-in"):
    st.markdown("Prove the same thing in **CoCo** by running the agent under each role: *Run MEVO_FILL_RATE_AGENT with SNOWFLAKE.CORTEX.DATA_AGENT_RUN on the question above, once with USE ROLE MEVO_FINANCE and once with USE ROLE MEVO_SUPPLY_CHAIN, and show both answers side by side.* Snowsight's role picker (bottom left) also changes the role for the agent playground under AI & ML, then Agents.")
render_explanation("Why this is the right pattern", "Policies live on the data, not in the app. One agent serves every role, and audit is one place (ACCOUNT_USAGE.POLICY_REFERENCES). That's what lets BI hand CoWork to the business without giving up control.")

render_clue("<b>Safe to share:</b> one agent and one link, and each role sees only what it should. Next, in Lab 3, we put the clues together into <b>the answer: what it takes to get back above 94%</b>.", "", "", "🔐")

# ---------------------------------------------------------------- Stretch
st.markdown("---")
st.markdown("### :material/rocket_launch: Stretch goals: run it like production")
st.caption(":material/savings: Optional, and each prompt uses AI credits. In a trial, pick one or two, and run each in a **new chat**.")
st.markdown("""Gurvinder asked for **best practices for warehouses, governance and cost control**. These prompts turn this morning's build into something you could hand to IT: right-sized compute, AI spend limits per user, audit-ready governance, and automated delivery. Pick any order; each one is safe to rerun.""")

render_sub("1", "Warehouse best practices")
render_story(
    """Most Snowflake cost is warehouse compute. A few settings decide whether BI queries cost cents or dollars.""",
    """- **Separate warehouses** for BI, data loading and ad hoc work, so a big load never slows the dashboards.
- **Start small** and switch off after 60 seconds idle; size up only when queries wait.
- **Time limits and tags** stop runaway queries and show who spent what.""",
    """**Today:** compute cost is one number on the bill.
**After this:** cost is split by team and by workload.
**So what:** BI can show IT what each team spends, and the Monday dashboard never waits.""",
)
render_prompt("Prompt L1.S1", "Review and Right-Size the Warehouses", """Act as a Snowflake cost reviewer for the Mevotech BI team. Use role ACCOUNTADMIN.

1. REVIEW: SHOW WAREHOUSES and list each one's size, AUTO_SUSPEND, AUTO_RESUME,
   scaling policy and STATEMENT_TIMEOUT_IN_SECONDS. Flag anything that breaks these rules:
   - WAREHOUSE_TYPE = STANDARD, GENERATION = '1' (not adaptive); XSMALL or SMALL unless there's a reason; AUTO_SUSPEND <= 60; AUTO_RESUME = TRUE
   - a statement timeout is set (for BI: 600 seconds)

2. SEPARATE WORKLOADS (IF NOT EXISTS, safe to rerun):
   - MEVO_BI_WH: STANDARD Gen 1, XSMALL, AUTO_SUSPEND 60, STATEMENT_TIMEOUT_IN_SECONDS 600,
     COMMENT 'BI dashboards, CoWork and the fill-rate agent'
   - MEVO_ELT_WH: STANDARD Gen 1, SMALL, AUTO_SUSPEND 60, COMMENT 'Data loading and Gold builds'
   - Grant USAGE on MEVO_BI_WH to MEVO_FINANCE and MEVO_SUPPLY_CHAIN

3. QUERY TAGS: set QUERY_TAG = 'mevotech-bi' for MEVO_FIN_ANALYST and MEVO_SC_PLANNER.

4. SHOW THE COST: credits by warehouse for the last 7 days from
   SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY (it can lag a few hours in a new
   account), plus the 5 slowest queries today from QUERY_HISTORY.

Finish with a 5-bullet warehouse standard I could add to AGENTS.md.""")
render_expected("A table of warehouses with any rule breaks flagged, two new right-sized warehouses with comments, and a short warehouse standard for the team.")

render_sub("2", "Cost control for AI and CoCo")
render_story(
    """AI is billed per request. Without limits, one keen user can spend a month's budget in a day.""",
    """Three layers, from broad to specific:

| Control | What it does |
|---|---|
| **Resource monitor** | A monthly cap on warehouse credits |
| **Per-user AI quota** | A monthly and daily AI limit per person, with an alert at 80% |
| **CoCo daily limit** | A 24-hour cap per person for CoCo |

Anyone can check their own usage with `SNOWFLAKE.LOCAL.MY_BUDGET_SUMMARY()`.""",
    """**Today:** you find out what AI cost when the bill arrives.
**After this:** every person has a known ceiling.
**So what:** roll CoCo and CoWork out to more people **with no budget surprises**.""",
)
render_prompt("Prompt L1.S2", "Resource Monitor for the BI Warehouse", """Create a resource monitor MEVO_BI_MONITOR (CREATE OR REPLACE):
- CREDIT_QUOTA = 200 per month, starting now (well above this trial's credits)
- NOTIFY at 75%, 90% and 100% only. Do NOT add SUSPEND or SUSPEND_IMMEDIATE:
  this is a lab, and a suspended MEVO_WH would stop every later step
- assign it to MEVO_WH (and MEVO_BI_WH if it exists)
Then SHOW RESOURCE MONITORS and explain what each trigger would do,
including what SUSPEND would do in production.""")
render_prompt("Prompt L1.S3", "Per-User AI Quota for the Business Roles", """Set up a per-user AI spending quota for Mevotech's business users.
Use role ACCOUNTADMIN; safe to rerun.

1. CREATE SCHEMA IF NOT EXISTS MEVO_HOL.COST_MGMT; USE SCHEMA MEVO_HOL.COST_MGMT
2. CREATE SNOWFLAKE.CORE.QUOTA IF NOT EXISTS MEVO_AI_GUARDRAIL()
3. Monitor the AI domains:
   CALL MEVO_AI_GUARDRAIL!ADD_SHARED_RESOURCE('SNOWFLAKE COCO');
   ... and the same for 'CORTEX AGENT' and 'SNOWFLAKE COWORK'
4. Scope: users directly granted MEVO_FINANCE or MEVO_SUPPLY_CHAIN
   SET_QUOTA_USER_SCOPE with {"applies_to": {"type": "GROUP_OF_USERS",
   "operator": "UNION", "roles": ["MEVO_FINANCE", "MEVO_SUPPLY_CHAIN"]}}
5. Limits (deliberately high for the lab): SET_PER_USER_LIMIT(100) monthly and
   SET_PER_USER_LIMIT(50, 'DAILY')
6. Warn early: ADD_NOTIFICATION_THRESHOLD(80, 'PROJECTED', TRUE, 'MONTHLY')
7. Show GET_CONFIG() and GET_USERS(), then
   SELECT * FROM TABLE(SNOWFLAKE.LOCAL.MY_BUDGET_SUMMARY())

Do NOT enable block enforcement in this lab. Just tell me the command
(SET_BLOCK_ENFORCEMENT_ENABLED) and when I'd use it in production.""")
render_expected("Quota MEVO_AI_GUARDRAIL with 100 credits/month and 50/day per user (alerts only, no blocking), covering MEVO_FIN_ANALYST and MEVO_SC_PLANNER (GET_USERS can take 10 to 15 minutes to show them), and an 80% projected-spend warning.")
render_prompt("Prompt L1.S4", "Daily CoCo Credit Limits per User", """Set daily CoCo credit limits.
Use role ACCOUNTADMIN.

1. Show the current values of CORTEX_CODE_DESKTOP_DAILY_EST_CREDIT_LIMIT_PER_USER,
   CORTEX_CODE_SNOWSIGHT_DAILY_EST_CREDIT_LIMIT_PER_USER and
   CORTEX_CODE_CLI_DAILY_EST_CREDIT_LIMIT_PER_USER at account level (-1 = unlimited)
2. Give only the persona user MEVO_SC_PLANNER a Snowsight limit of 50 credits per rolling
   24 hours (high on purpose, so it never gets in the way), and show
   SHOW PARAMETERS LIKE 'CORTEX_CODE_SNOWSIGHT%' IN USER MEVO_SC_PLANNER
3. Explain in a short table what -1, 0 and a positive value mean, and how a user-level
   value overrides the account level

Don't change the account-level limits (that would affect me too).""")
st.warning(""":material/shield: **These limits are set high on purpose so they never stop the lab.** Your trial has about **$40 of AI** and **$400 of total credits**. The monitor only **notifies** (no suspend), the AI quota only **alerts** (no blocking), and the CoCo limit applies only to the persona user, not to you. In production you'd set lower numbers and turn on suspend or blocking.

- **Never** set an account-level CoCo limit of 0 here: it blocks CoCo for you too.
- To undo anything: `ALTER USER MEVO_SC_PLANNER UNSET CORTEX_CODE_SNOWSIGHT_DAILY_EST_CREDIT_LIMIT_PER_USER;` · `DROP RESOURCE MONITOR MEVO_BI_MONITOR;` · `DROP SNOWFLAKE.CORE.QUOTA MEVO_HOL.COST_MGMT.MEVO_AI_GUARDRAIL;`""")

render_sub("3", "Governance best practices")
render_story(
    """Step 8 protected margin and regions. In production you also need to **find** sensitive data automatically and **prove** who looked at it.""",
    """- **Tags** label sensitive columns, and one rule then protects every tagged column, including new ones.
- **Classification** scans tables and suggests what looks personal or sensitive.
- **Access history** shows who read which column, and when.""",
    """**Today:** proving data is protected means a manual review.
**After this:** protection follows the label, and every access is logged.
**So what:** answer auditors **from a query, not a spreadsheet**.""",
)
render_prompt("Prompt L1.S5", "Tag, Classify and Audit", """Apply governance best practices to MEVO_HOL. Use role ACCOUNTADMIN; safe to rerun.

1. TAGS: CREATE TAG IF NOT EXISTS MEVO_HOL.ANALYTICS.SENSITIVITY
   with ALLOWED_VALUES 'PUBLIC', 'INTERNAL', 'CONFIDENTIAL'.
   Tag UNIT_COST, GROSS_MARGIN and PENALTY_RATE_PCT as 'CONFIDENTIAL'.

2. CLASSIFY: run SYSTEM$CLASSIFY on MEVO_HOL.SILVER.DIM_CUSTOMER and summarise which
   columns it thinks are sensitive (don't auto-apply tags).

3. ROLE REVIEW: list every role with access to MEVO_HOL.GOLD and what it can do.
   Flag anything broader than least privilege (for example grants to PUBLIC).

4. AUDIT: from SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY (may lag up to 3 hours), show which
   users read GROSS_MARGIN in the last 7 days. If it's empty because the account is new,
   show me the query to run tomorrow.

5. Write a 6-bullet governance checklist for the Mevotech BI team.""")

render_sub("4", "Automate it")
render_story(
    """The best report is the one nobody has to ask for. Red flags should arrive before the 9 AM stand-up.""",
    """- **CoWork automations** run a saved question on a schedule, for example a *Morning Brief* every weekday at 9 AM.
- A **Snowflake task** runs SQL on a schedule, for a red-flag table everyone can query.
- Both use the same permissions, so the access rules still apply.""",
    """**Today:** someone builds the morning summary by hand.
**After this:** it's waiting for you when you log in.
**So what:** Supply Chain starts every day knowing **which customers and parts need attention**.""",
)
st.markdown("""**In CoWork (2 min):** on the CoWork home page, under **Try automations**, choose **Morning Brief** and set it to every weekday at 9 AM, with the prompt:
*"Using Mevotech Fill Rate Assistant: fill rate month to date vs 94%, the 3 customers furthest below target, any HIGH risk SKUs, and penalty exposure this month. 5 bullets."*""")
render_prompt("Prompt L1.S6", "Daily Red-Flag Table with a Task", """Create a daily fill-rate red-flag job in MEVO_HOL.ANALYTICS (safe to rerun):

1. CREATE OR REPLACE TABLE FILL_RATE_RED_FLAGS (RUN_DATE, FLAG_TYPE, SUBJECT, DETAIL, SEVERITY)
2. A stored procedure REFRESH_RED_FLAGS() that, using "today" = MAX(ORDER_DATE), inserts:
   - contracted customers below their target this month (SEVERITY HIGH if > 5 points below)
   - SKUs with RISK_TIER = 'HIGH' from GOLD.SKU_STOCK_RISK
   - a one-line summary written with AI_COMPLETE from those rows
3. A task REFRESH_RED_FLAGS_DAILY on MEVO_WH with
   SCHEDULE = 'USING CRON 0 7 * * 1-5 America/Toronto' that calls it.
   Leave the task SUSPENDED; run the procedure once now and show the table.""")

render_sub("5", "Share it as an artifact")
render_story(
    """Not everyone will open CoWork. Leadership wants a one-page summary they can click.""",
    """- An **artifact** is a dashboard or one-page report you publish from Snowsight and share with roles.
- People open it in CoWork or Snowsight, and each person sees only their own data.""",
    """**Today:** a weekly PDF goes round by email and is out of date by Tuesday.
**After this:** leadership has one live link.
**So what:** **the same numbers, always current**, with no attachments.""",
)
render_prompt("Prompt L1.S7", "Fill-Rate Weekly Summary as an HTML Artifact", """Build a one-page HTML report "Mevotech Fill Rate: Weekly Summary" from
MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV, using Mevotech blue #2B75BB and charcoal #24282B:
- headline: fill rate MTD vs 94% target
- a small table: the 5 contracted customers furthest below target, with penalty exposure
- 3 bullets: top short-ship reasons in the last 4 weeks
Save it as fill_rate_weekly_summary.html in my workspace, then tell me how to create an
artifact from it and share it with role MEVO_FINANCE.""")
st.caption(":material/menu_book: Docs: [Create and share a dashboard or HTML report](https://docs.snowflake.com/en/user-guide/snowflake-artifacts-create-share) · [Per-user quotas](https://docs.snowflake.com/en/user-guide/budgets/per-user-quotas) · [CoCo daily credit limits](https://docs.snowflake.com/en/user-guide/cortex-code/credit-usage-limit) · [CoCo cost controls](https://docs.snowflake.com/en/user-guide/cortex-code/cost-controls)")

render_check("""Check Lab 1, change nothing: confirm tables in MEVO_HOL.GOLD (FACT_ORDER_LINE_FILL, CUSTOMER_MONTHLY_FILL, SKU_STOCK_RISK), semantic view ANALYTICS.MEVO_FILL_RATE_SV, search service ANALYTICS.MEVO_KNOWLEDGE_SEARCH (ACTIVE), agent ANALYTICS.MEVO_FILL_RATE_AGENT, masking policy ANALYTICS.MASK_COST_MARGIN and row access policy ANALYTICS.RAP_CUSTOMER_REGION, and roles MEVO_FINANCE and MEVO_SUPPLY_CHAIN. PASS or FAIL for each.""")

st.success(""":material/arrow_forward: **Next: Lab 3, Part A (about 15 min, before lunch).** Build a fill-rate **dashboard** on the semantic view you just made, and share it into CoWork with the same roles. Then after lunch, Lab 2 forecasts next quarter's sales on the **same Gold and Silver tables**, and you plug the forecast into this agent and the dashboard.""")
