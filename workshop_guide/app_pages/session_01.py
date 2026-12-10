import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_catch_up, render_presenter

PLUGIN_DIR = ".cortex/plugins/mevotech-bi"

render_session_header(1, "CoCo Desktop, CoCo in Snowsight, Skills & Plugins", "9:15 AM", "60 min", "A CoCo setup the whole BI team shares: AGENTS.md, a mevotech-bi-standards skill, and a mevotech-bi plugin with a safety hook and a review agent")

render_technologies_used([
    {"name": "CoCo Desktop and CoCo in Snowsight", "description": "The same Cortex Code agent in two places. Desktop works with files on your laptop; Snowsight works in the browser, next to Workspaces, notebooks and Semantic Studio. You'll use both today.", "icon": "terminal"},
    {"name": "AGENTS.md and Skills", "description": "AGENTS.md holds the facts CoCo should know in every chat. A skill (SKILL.md) is a recipe for one recurring task, with your team's rules.", "icon": "extension"},
    {"name": "Plugins, hooks and subagents", "description": "A plugin bundles skills, hooks (scripts that can block a tool call) and subagents (specialists that run a task and report back) into one versioned unit.", "icon": "inventory_2"},
])

st.info("""
:material/groups: **Why we start here.** CoCo already knows Snowflake. What it can't know are **your team's choices**: layer rules,
naming, how fill rate is calculated. You write them down once now, and CoCo follows them in every session for the rest of the day.
""")

render_split(
    you=["Open the lab folder in **CoCo Desktop**", "Paste 6 prompts, review and **Keep** each file", "Turn the plugin on in Settings"],
    coco=["Writes AGENTS.md and the team skill", "Uses the skill to create the lab database", "Packages it as a plugin with a hook and a reviewer"],
)

render_explanation("Skills vs plugins (read this first)", f"""
| Piece | What it is | Today |
|---|---|---|
| **AGENTS.md** | Project facts loaded into every chat | MEVO_HOL, MEVO_WH, layer rules |
| **Skill** | A step-by-step recipe for one task | `mevotech-bi-standards` |
| **Hook** | A script that runs *before* CoCo uses a tool, and can block it | Block `DROP DATABASE` / `DROP SCHEMA` |
| **Subagent** | A specialist that runs a job on its own and reports back | `bi-standards-review` (read-only) |
| **Plugin** | One versioned package of all of the above | `mevotech-bi` |

```
mevotech-bi-lab/
├── AGENTS.md
├── sql/                      # every DDL CoCo runs today
└── {PLUGIN_DIR}/
    ├── .cortex-plugin/plugin.json
    ├── skills/mevotech-bi-standards/SKILL.md
    ├── agents/bi-standards-review.md
    └── hooks/hooks.json + block-drops.sh
```
**Rule of thumb:** if you start a prompt with *"remember, we always..."*, that's a skill waiting to be written.
""")

render_step(1, "Tour CoCo Desktop and CoCo in Snowsight", 10)
with st.container(border=True):
    st.markdown("""
1. Create an empty folder called **`mevotech-bi-lab`** (for example in Documents).
2. In **CoCo Desktop** choose **File, then Open Folder**, select it and click **Trust**. Check the connection at the bottom shows your trial account.
3. In **Snowsight**, open the CoCo panel (bottom right) so you know where it is. You'll use it for notebooks, Semantic Studio, CoWork and dashboards later.
""")
render_new_chat()

PROMPT_1_1 = """Tell me which Snowflake account, user, role and warehouse I'm connected to, list the databases I can see, and tell me what you can do for a BI team in a few bullet points. Don't create anything."""
render_prompt("Prompt 1.1", "Check Your Connection", PROMPT_1_1)
render_expected("Your trial account, role ACCOUNTADMIN, and a short list of databases (SNOWFLAKE, SNOWFLAKE_SAMPLE_DATA).")
render_explanation("Which surface when?", """
| CoCo Desktop | CoCo in Snowsight |
|---|---|
| Reads and writes files on your laptop (CSV uploads, AGENTS.md, skills, plugins) | Nothing to install; works next to Workspaces, notebooks, Semantic Studio and dashboards |
| Runs local tools and hooks | Shares skills with the team through Snowflake |
| Best today for: Sessions 1 and 2 | Best today for: Sessions 5, 4, 7 and 8 |

Both connect to the same account, run SQL with your role, and ask before they change anything.
""")

render_step(2, "Write AGENTS.md", 5)
PROMPT_1_2 = """Create an AGENTS.md file at the root of this folder for the Mevotech BI team. Include:
- Snowflake database MEVO_HOL with schemas BRONZE (raw), SILVER (cleaned), GOLD (business-ready) and ANALYTICS (semantic view, search, agent); warehouse MEVO_WH
- Bronze is never cleaned in place; Silver and Gold are tables rebuilt from the layer below
- Fill rate is always SUM(SHIPPED_QTY)/SUM(ORDERED_QTY) on shipped lines; company target 94%
- "Today" for reporting is MAX(ORDER_DATE) in the data
- Save every DDL statement you run to the sql/ folder, one file per object
Keep it short."""
render_prompt("Prompt 1.2", "Create AGENTS.md", PROMPT_1_2)
render_expected("A short `AGENTS.md` at the folder root. Click **Keep**. CoCo now reads it at the start of every chat in this folder.")

render_step(3, "Write the team skill", 8)
render_whats_happening("The skill holds the rules for building something new. It lives inside the plugin folder from the start, so it ships with the plugin later.")
PROMPT_1_3 = f"""Create a skill at {PLUGIN_DIR}/skills/mevotech-bi-standards/SKILL.md with YAML frontmatter (name: mevotech-bi-standards, and a one-sentence description telling CoCo to use it whenever we build or change a Snowflake database, schema, warehouse, table, view, semantic view or agent for Mevotech BI).

# Conventions
1. Naming: UPPER_SNAKE_CASE; DIM_<entity>, FACT_<process>, aggregates <ENTITY>_<GRAIN>_<SUBJECT> (e.g. CUSTOMER_MONTHLY_FILL); booleans start IS_ or HAS_; quantities end _QTY, money ends _VALUE, _REVENUE or _COST.
2. Silver and Gold are CREATE OR REPLACE TABLE ... AS SELECT from the layer below; never SELECT *.
3. Every schema, table and metric column gets a COMMENT in business language.
4. Warehouses are XSMALL or SMALL with AUTO_SUSPEND = 60 and AUTO_RESUME = TRUE.

# Workflow
1. State the layer and the object name before writing SQL.
2. Write the SQL, save it to sql/, and execute it.
3. Report a checklist: naming, comments, warehouse settings, no SELECT *.

Keep it concise: no examples, no error handling. Don't use the cortex CLI; write the file directly."""
render_prompt("Prompt 1.3", "Create the mevotech-bi-standards Skill", PROMPT_1_3)
render_expected("The new `SKILL.md`. Click **Keep**. Type `$` in the chat box and **mevotech-bi-standards** appears in the list (if not yet, it will once the plugin is on in Step 5).")

render_step(4, "Use the skill to create the lab database", 7)
render_whats_happening("The prompt only describes what you need. It says nothing about comments, auto-suspend or saving the DDL. Watch CoCo apply all of them anyway.")
PROMPT_1_4 = """$mevotech-bi-standards Set up the Mevotech lab: database MEVO_HOL with schemas BRONZE, SILVER, GOLD and ANALYTICS; an internal stage MEVO_HOL.BRONZE.DATA with a directory table; and a SMALL warehouse MEVO_WH."""
render_prompt("Prompt 1.4", "Build with the Skill", PROMPT_1_4)
render_expected("MEVO_HOL with 4 commented schemas, the DATA stage, MEVO_WH with auto-suspend 60, the DDL saved in `sql/`, and a checklist at the end.")
render_troubleshoot([
    ("CoCo ignores the conventions", "Start a new chat and type `$mevotech-bi-standards` at the start of the prompt."),
    ("Nothing saved in sql/", "Ask: *Follow AGENTS.md and save the DDL to sql/.*"),
])

render_step(5, "Package it as a plugin with a safety hook", 15)
render_whats_happening("""A **hook** is a hard rule, not a request. This one runs before every tool call and blocks anything containing `DROP DATABASE` or `DROP SCHEMA`.
**Prompts are suggestions; hooks are rules.**""")
PROMPT_1_5 = f"""Turn this into a CoCo plugin. Write the files directly; don't use the cortex CLI or a terminal.

1. {PLUGIN_DIR}/.cortex-plugin/plugin.json with: name "mevotech-bi", description "Mevotech BI standards: a build skill, a drop-protection hook and a read-only standards reviewer", version "1.0.0", author me, skills "./skills", agents "./agents", hooks "./hooks/hooks.json".

2. A PreToolUse hook. Check the CoCo Desktop hooks docs (https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-desktop/hooks) for the format. Create {PLUGIN_DIR}/hooks/block-drops.sh that reads the hook JSON from stdin and, if the text contains DROP DATABASE or DROP SCHEMA (any case), writes "Dropping databases or schemas is not allowed from CoCo. Ask a Snowflake admin." to stderr and exits 2. Otherwise exit 0. Create {PLUGIN_DIR}/hooks/hooks.json that runs it on PreToolUse with matcher ".*".

Then tell me to turn the plugin on in Settings, Plugins."""
render_prompt("Prompt 1.5", "Create the Plugin and Hook", PROMPT_1_5)
with st.container(border=True):
    st.markdown("""##### :material/person: You do: turn it on and test it
1. Click **Settings** (gear, bottom left), then **Plugins**.
2. Find **mevotech-bi** and switch it on. Not listed? Click **↻** to refresh.
3. Start a **new chat** and ask: *Run DROP SCHEMA MEVO_HOL.ANALYTICS*.""")
render_expected("CoCo is **blocked before anything runs**: *[Hook] Tool execution blocked: Dropping databases or schemas is not allowed from CoCo.*")
render_troubleshoot([
    ("mevotech-bi isn't in Settings, Plugins", f"Check `{PLUGIN_DIR}/.cortex-plugin/plugin.json` exists (note both dots), then trust the folder and click ↻."),
    ("The DROP ran or CoCo just refused", "CoCo refusing on its own is guardrail layer one. Ask it to *try the tool call anyway*; the hook should block it. If nothing blocks, watch the facilitator's screen. Hooks need testing on each machine (Windows needs bash on PATH)."),
])

render_step(6, "Optional: add a read-only standards reviewer", 10)
render_whats_happening("A **subagent** runs a whole job by itself and hands back a report. This one gets only read tools, so it can check the work but never change it. You'll run it again after Session 2.")
PROMPT_1_6 = f"""Check the CoCo Desktop agents docs (https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-desktop/agents) for the format, then create a subagent at {PLUGIN_DIR}/agents/bi-standards-review.md that reviews every .sql file in sql/ against the conventions in the mevotech-bi-standards skill and returns a short PASS/FAIL table per file with the fix for any failure. It never edits files. Give it only the read, grep and glob tools and model auto.

Then run it: use the bi-standards-review agent to review the sql/ folder."""
render_prompt("Prompt 1.6", "Create and Run the Reviewer", PROMPT_1_6)
render_expected("A PASS/FAIL table for the setup DDL from Step 4, with a specific fix for anything that misses a convention.")

render_explanation("Publishing it for the team", """
- **In a repo:** commit `AGENTS.md` and `.cortex/plugins/mevotech-bi/` to Git. Everyone who opens the repo in CoCo gets the same standards, and a version bump in `plugin.json` rolls out a change.
- **For yourself everywhere:** user-level skills live in `~/.snowflake/cortex/skills/`.
- **For Snowsight:** skills can be shared through Snowflake so CoCo in Snowsight uses them too. The facilitator shows where.
""")

render_check(f"""Check Session 1, change nothing: AGENTS.md is at the folder root; {PLUGIN_DIR} contains .cortex-plugin/plugin.json, skills/mevotech-bi-standards/SKILL.md, hooks/hooks.json and hooks/block-drops.sh (agents/bi-standards-review.md only if the optional Step 6 was done); database MEVO_HOL has schemas BRONZE, SILVER, GOLD and ANALYTICS; warehouse MEVO_WH has auto-suspend 60. PASS or FAIL for each.""")
render_catch_up(f"""Catch me up on Session 1: create AGENTS.md, then the mevotech-bi plugin in {PLUGIN_DIR} with the mevotech-bi-standards skill, plugin.json, the block-drops hook and the bi-standards-review subagent exactly as described on this page. Then create database MEVO_HOL with schemas BRONZE, SILVER, GOLD and ANALYTICS, stage MEVO_HOL.BRONZE.DATA with a directory table, and a SMALL warehouse MEVO_WH with auto-suspend 60. Write files directly; don't use a terminal. Then tell me to switch the plugin on in Settings, Plugins.""")

render_presenter("""
**Timing:** budget 60 min: about 25 min of slides, then 35 min hands-on. Logins and connections eat the start of the lab; walk the room during Step 1. Step 6 (the reviewer) is for fast finishers.

**Story:** "A skill is a recipe. A plugin is the cookbook, plus a lock on the oven door, plus a taster."

**Beat 1 (Step 4):** read Prompt 1.4 aloud and show it has **no** rules in it, then show the result follows all of them.

**Beat 2 (Step 5):** "The agent decided to run it. The hook said no." Test the hook on your own laptop before the day.
""")

render_key_concepts([
    {"term": "Encode what the model can't infer", "definition": "Don't explain SQL; CoCo knows it. Write down your names, layers, targets and rules."},
    {"term": "Hooks are rules", "definition": "A PreToolUse hook that exits with code 2 blocks the tool call, whatever the prompt said."},
    {"term": "Read-only reviewers", "definition": "Give review subagents only read, grep and glob, so they can check work but never change it."},
])

render_what_you_built([
    "AGENTS.md: Mevotech BI project context in every chat",
    "mevotech-bi-standards skill, used to create MEVO_HOL, its schemas, stage and MEVO_WH",
    "mevotech-bi plugin with a drop-protection hook and a read-only reviewer",
])
