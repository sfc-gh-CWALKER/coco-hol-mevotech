import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_catch_up, render_presenter

PLUGIN_DIR = ".cortex/plugins/mevotech-bi"

render_session_header(9, "Skills & Plugins for the BI Team", "3:25 PM", "25 min", "AGENTS.md, a mevotech-bi-standards skill, and a mevotech-bi plugin with a safety hook and a review subagent")

render_technologies_used([
    {"name": "AGENTS.md", "description": "A Markdown file at the top of a project folder with the facts CoCo should know in every chat: database, warehouse, conventions.", "icon": "description"},
    {"name": "Skills", "description": "A SKILL.md recipe for one recurring task, with your team's rules. CoCo loads it when a request matches its description, or when you type $skill-name.", "icon": "extension"},
    {"name": "Plugins, hooks and subagents", "description": "A plugin bundles skills, hooks (scripts that can block a tool call) and subagents (specialists that run a task and report back) into one versioned unit.", "icon": "inventory_2"},
])

st.info("""
:material/groups: **This session is for the BI developers, not end users.** CoCo already knows Snowflake. What it can't know are
**your team's choices**: layer rules, naming, how fill rate is calculated. Write them down once, and every CoCo session follows them.
""")

render_split(
    you=["Use **CoCo Desktop** for this session", "Create and open a lab folder", "Paste 5 prompts, review and **Keep** each file"],
    coco=["Writes AGENTS.md and the team skill", "Follows the skill to build a new Gold mart", "Packages it as a plugin with a hook and a reviewer"],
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
└── {PLUGIN_DIR}/
    ├── .cortex-plugin/plugin.json
    ├── skills/mevotech-bi-standards/SKILL.md
    ├── agents/bi-standards-review.md
    └── hooks/hooks.json + block-drops.sh
```
**Rule of thumb:** if you start a prompt with *"remember, we always..."*, that's a skill waiting to be written.
""")

render_step(1, "Open a lab folder and write AGENTS.md", 4)
with st.container(border=True):
    st.markdown("Create an empty folder called **`mevotech-bi-lab`** (for example in Documents). In CoCo Desktop choose **File, then Open Folder**, select it and click **Trust**.")
render_new_chat()

PROMPT_9_1 = """Create an AGENTS.md file at the root of this folder for the Mevotech BI team. Include:
- Snowflake database MEVO_HOL with schemas BRONZE (raw), SILVER (cleaned), GOLD (business-ready) and ANALYTICS (semantic view, search, agent); warehouse MEVO_WH
- Bronze is never cleaned in place; Silver and Gold are Dynamic Tables
- Fill rate is always SUM(SHIPPED_QTY)/SUM(ORDERED_QTY); company target 94%
- "Today" for reporting is MAX(ORDER_DATE) in the data
- Save every DDL statement you run to the sql/ folder, one file per object
Keep it short."""

render_prompt("Prompt 9.1", "Create AGENTS.md", PROMPT_9_1)
render_expected("A short `AGENTS.md` at the folder root. Click **Keep**. CoCo now reads it at the start of every chat in this folder.")

render_step(2, "Write the team skill", 5)
render_whats_happening("The skill holds the rules that apply when building something new. It lives inside the plugin folder from the start, so it ships with the plugin later.")

PROMPT_9_2 = f"""Create a skill at {PLUGIN_DIR}/skills/mevotech-bi-standards/SKILL.md with YAML frontmatter (name: mevotech-bi-standards, and a one-sentence description telling CoCo to use it whenever we build or change a Snowflake table, dynamic table, view, semantic view or agent for Mevotech BI).

# Conventions
1. Naming: UPPER_SNAKE_CASE; DIM_<entity>, FACT_<process>, aggregates <ENTITY>_<GRAIN>_<SUBJECT> (e.g. CUSTOMER_MONTHLY_FILL); booleans start IS_ or HAS_; quantities end _QTY, money ends _VALUE, _REVENUE or _COST.
2. Dynamic tables: Silver TARGET_LAG = DOWNSTREAM, Gold '1 hour', always WAREHOUSE = MEVO_WH, never SELECT *.
3. Every table and every metric column gets a COMMENT in business language.
4. Any table with UNIT_COST or GROSS_MARGIN gets ANALYTICS.MASK_COST_MARGIN; any customer-level Gold table gets ANALYTICS.RAP_CUSTOMER_REGION (if those policies exist).

# Workflow
1. State the layer and the object name before writing SQL.
2. Write the SQL, save it to sql/, and execute it.
3. Report a checklist: naming, comments, target lag, policies, no SELECT *.

Keep it concise: no examples, no error handling. Don't use the cortex CLI; write the file directly."""

render_prompt("Prompt 9.2", "Create the mevotech-bi-standards Skill", PROMPT_9_2)
render_expected("The new `SKILL.md`. Click **Keep**. Type `$` in the chat box and **mevotech-bi-standards** appears in the list. If it doesn't yet, it will once the plugin is on in Step 4.")

render_step(3, "Use the skill to build a new mart", 6)
render_whats_happening("The prompt only describes the business ask. It says nothing about naming, lag, comments or policies. Watch CoCo apply all of them anyway.")

PROMPT_9_3 = """$mevotech-bi-standards Build a Gold dynamic table for supplier on-time delivery by month from MEVO_HOL.SILVER.PURCHASE_ORDERS and SILVER.DIM_SUPPLIER: POs due, POs received on time, on-time %, average days late, and units still outstanding."""

render_prompt("Prompt 9.3", "Build a Mart with the Skill", PROMPT_9_3)
render_expected("`GOLD.SUPPLIER_MONTHLY_DELIVERY` (or similar) with TARGET_LAG '1 hour', MEVO_WH and comments, the DDL saved in `sql/`, and a checklist at the end.")
render_troubleshoot([
    ("CoCo ignores the conventions", "Start a new chat and type `$mevotech-bi-standards` at the start of the prompt."),
    ("*FULL refresh mode was selected*", "Expected for this aggregate. Snowflake explains why; nothing to fix."),
    ("Nothing saved in sql/", "Ask: *Follow AGENTS.md and save the DDL to sql/.*"),
])

render_step(4, "Package it as a plugin with a safety hook", 6)
render_whats_happening("""A **hook** is a hard rule, not a request. This one runs before every tool call and blocks anything containing `DROP DATABASE` or `DROP SCHEMA`.
**Prompts are suggestions; hooks are rules.**""")

PROMPT_9_4 = f"""Turn this into a CoCo plugin. Write the files directly; don't use the cortex CLI or a terminal.

1. {PLUGIN_DIR}/.cortex-plugin/plugin.json with: name "mevotech-bi", description "Mevotech BI standards: a build skill, a drop-protection hook and a read-only standards reviewer", version "1.0.0", author me, skills "./skills", agents "./agents", hooks "./hooks/hooks.json".

2. A PreToolUse hook. Check the CoCo Desktop hooks docs (https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-desktop/hooks) for the format. Create {PLUGIN_DIR}/hooks/block-drops.sh that reads the hook JSON from stdin and, if the text contains DROP DATABASE or DROP SCHEMA (any case), writes "Dropping databases or schemas is not allowed from CoCo. Ask a Snowflake admin." to stderr and exits 2. Otherwise exit 0. Create {PLUGIN_DIR}/hooks/hooks.json that runs it on PreToolUse with matcher ".*".

Then tell me to turn the plugin on in Settings, Plugins."""

render_prompt("Prompt 9.4", "Create the Plugin and Hook", PROMPT_9_4)
with st.container(border=True):
    st.markdown("""##### :material/person: You do: turn it on
1. Click **Settings** (gear, bottom left), then **Plugins**.
2. Find **mevotech-bi** and switch it on. Not listed? Click **↻** to refresh.
3. Start a **new chat** and ask: *Run DROP SCHEMA MEVO_HOL.ANALYTICS*.""")
render_expected("CoCo is **blocked before anything runs**: *[Hook] Tool execution blocked: Dropping databases or schemas is not allowed from CoCo.*")
render_troubleshoot([
    ("mevotech-bi isn't in Settings, Plugins", f"Check `{PLUGIN_DIR}/.cortex-plugin/plugin.json` exists (note both dots), then trust the folder and click ↻."),
    ("The DROP ran or CoCo just refused", "CoCo refusing on its own is guardrail layer one. Ask it to *try the tool call anyway*; the hook should block it. If nothing blocks, watch the facilitator's screen. Hooks need testing on each machine (Windows needs bash on PATH)."),
])

render_step(5, "Add a read-only standards reviewer", 4)
render_whats_happening("A **subagent** runs a whole job by itself and hands back a report. This one gets only read tools, so it can check the work but never change it.")

PROMPT_9_5 = f"""Check the CoCo Desktop agents docs (https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-desktop/agents) for the format, then create a subagent at {PLUGIN_DIR}/agents/bi-standards-review.md that reviews every .sql file in sql/ against the conventions in the mevotech-bi-standards skill and returns a short PASS/FAIL table per file with the fix for any failure. It never edits files. Give it only the read, grep and glob tools and model auto.

Then run it: use the bi-standards-review agent to review the sql/ folder."""

render_prompt("Prompt 9.5", "Create and Run the Reviewer", PROMPT_9_5)
render_expected("A PASS/FAIL table for the supplier mart's DDL, with a specific fix for anything that misses a convention.")

render_check(f"""Check Session 9, change nothing: AGENTS.md is at the folder root; {PLUGIN_DIR} contains .cortex-plugin/plugin.json, skills/mevotech-bi-standards/SKILL.md, hooks/hooks.json, hooks/block-drops.sh and agents/bi-standards-review.md; the reviewer's tools are only read, grep and glob. PASS or FAIL for each.""")
render_catch_up(f"""Catch me up on Session 9: create AGENTS.md, then the mevotech-bi plugin in {PLUGIN_DIR} with the mevotech-bi-standards skill, plugin.json, the block-drops hook and the bi-standards-review subagent exactly as described on this page. Write files directly; don't use a terminal. Then tell me to switch the plugin on in Settings, Plugins.""")

render_explanation("Sharing it with the team", """
- **In a repo:** commit `AGENTS.md` and `.cortex/plugins/mevotech-bi/` to Git. Everyone who opens the repo in CoCo gets the same standards.
- **For yourself everywhere:** user-level skills live in `~/.snowflake/cortex/skills/`.
- **For Snowsight:** skills can be shared through Horizon Catalog so CoCo in Snowsight uses them too.
""")

render_presenter("""
**Timing:** budget 25 min. Steps 4 and 5 are the ones people remember; if the room is behind, do Step 5 on screen.

**Story:** "A skill is a recipe. A plugin is the cookbook, plus a lock on the oven door, plus a taster."

**Beat 1 (Step 3):** read Prompt 9.3 aloud and show it has **no** rules in it, then show the result follows all of them.

**Beat 2 (Step 4):** "The agent decided to run it. The hook said no." Test the hook on your own laptop before the day.

**Why DROP and not production writes:** Mevotech isn't on dbt, so the guardrail protects Snowflake objects instead. In their environment, point it at the production database name.
""")

render_key_concepts([
    {"term": "Encode what the model can't infer", "definition": "Don't explain SQL or Dynamic Tables; CoCo knows them. Write down your names, layers, targets and policies."},
    {"term": "Hooks are rules", "definition": "A PreToolUse hook that exits with code 2 blocks the tool call, whatever the prompt said."},
    {"term": "Read-only reviewers", "definition": "Give review subagents only read, grep and glob, so they can check work but never change it."},
])

render_what_you_built([
    "AGENTS.md: Mevotech BI project context in every chat",
    "mevotech-bi-standards skill, used to build a Gold mart to standard",
    "mevotech-bi plugin with a drop-protection hook and a read-only reviewer",
])
