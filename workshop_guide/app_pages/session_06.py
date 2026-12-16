import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built, render_step, render_split, render_new_chat, render_whats_happening, render_expected, render_troubleshoot, render_check, render_catch_up, render_presenter

render_session_header(6, "Cortex Agent", "2:00 PM", "30 min", "MEVO_FILL_RATE_AGENT with Analyst + Search + a custom fill-rate recovery tool")

render_technologies_used([
    {"name": "Cortex Agent (CREATE AGENT)", "description": "An orchestrator that plans, picks tools, runs them, checks results and responds. It's the same object CoWork, Teams/M365 Copilot and MCP clients all call.", "icon": "smart_toy"},
    {"name": "Tool Orchestration", "description": "Routes 'what' questions to Cortex Analyst (semantic view) and 'why' questions to Cortex Search, and combines both for mixed questions.", "icon": "route"},
    {"name": "Custom Tools (UDFs)", "description": "Your own business logic as a SQL or Python function the agent can call, here a fill-rate recovery calculator.", "icon": "build"},
])

render_split(
    you=["Paste 3 prompts", "Check which tools the agent picked"],
    coco=["Creates MEVO_FILL_RATE_AGENT with Analyst, Search and charts", "Tests structured, document and mixed questions", "Adds a custom recovery calculator"],
)
render_new_chat()

render_step(1, "Create the agent", 6)
render_whats_happening("One agent that knows when to ask the semantic view (numbers) and when to search documents (why). Sessions 7 and 8 reuse this same object.")

PROMPT_6_1 = """In MEVO_HOL.ANALYTICS, create a Cortex Agent called MEVO_FILL_RATE_AGENT.

It should:
- Use claude-sonnet-4-5 as the orchestration model (not auto, to save trial credits)
- Have a COMMENT and PROFILE display name "Mevotech Fill Rate Assistant"
- Have three tools: the MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_SV semantic view (Cortex Analyst, for structured data queries), the MEVO_HOL.ANALYTICS.MEVO_KNOWLEDGE_SEARCH Cortex Search service (for unstructured document search, with id_column DOC_ID and title_column DOC_TYPE), and data_to_chart
- Include instructions defining it as the Mevotech Fill Rate Assistant for Finance, Supply Chain and Sales, guiding it to use structured data for fill rate, sales, short-shipped units, penalty exposure, stock risk and MTD/YTD questions, and search for contract terms, penalty clauses, allocation policy, customer case notes and supplier delay reports
- Mention domain context: Mevotech is a build-to-stock aftermarket steering, suspension and driveline parts manufacturer (control arms, ball joints, tie rods, stabilizer links, wheel hub assemblies, TTX brake pads; brands TTX, Supreme, Original Grade). Fill rate target is 94%, and contracted customers have their own target and penalty rate. Below target is a red flag. Always state fill rate vs target, and when explaining a low fill rate, check both the numbers (by reason, product line, supplier) and the documents (case notes, supplier reports, contract terms).
- Response instructions: lead with the answer in one sentence, then supporting numbers. Flag red items clearly. Keep it concise for business users.
- Include 4 sample questions spanning both tools

Execute and show confirmation."""

render_prompt("Prompt 6.1", "Create the Cortex Agent", PROMPT_6_1)
render_expected("Agent MEVO_FILL_RATE_AGENT created in MEVO_HOL.ANALYTICS with 3 tools.")

render_step(2, "Test the agent", 8)

render_explanation("What this prompt does", """
Creates **one agent the whole business can use**:

- **Structured questions** go to Cortex Analyst via MEVO_FILL_RATE_SV
- **Unstructured questions** go to Cortex Search over contracts, cases and supplier reports
- **Mixed questions** use both tools, and the agent combines the results

This agent object is what CoWork (Session 7), Dashboards and Streamlit (Session 8), Teams / M365 Copilot and MCP clients (wrap-up) all call. You build it once and govern it once.
""")

PROMPT_6_2 = """Test MEVO_FILL_RATE_AGENT in MEVO_HOL.ANALYTICS with these queries:

1. (Structured) "What is our fill rate month to date, and which 3 customers are furthest below their target?"
2. (Unstructured) "What does our allocation policy say about which customers get stock first when we're short?"
3. (Mixed) "Why is Keystone Fleet Parts below target, and what does their contract say happens if this continues?"
4. (Mixed) "Which SKUs are at high stock risk, and what have the suppliers told us about when stock will arrive?"

Show the responses and note which tools the agent selected for each."""

render_prompt("Prompt 6.2", "Test the Agent", PROMPT_6_2)
render_expected("4 answers. Q1 used Analyst, Q2 used Search, Q3 and Q4 used both. Each answer takes 20 to 60 seconds.")

render_explanation("What to look for", """
- Q1 uses **Analyst only**. Check that the fill rate is vs target and the MTD window is anchored correctly.
- Q2 uses **Search only** (CTR-POL-02).
- Q3 uses **both**: numbers on Keystone's decline by reason and product line, plus the contract's escalation clause.
- Q4 uses **both**: high-risk SKUs from Gold plus supplier delay reports with recovery dates.

You can also test in Snowsight under **AI & ML, then Agents, then MEVO_FILL_RATE_AGENT**, and inspect each tool call in the trace.
""")

render_step(3, "Add a custom tool", 8)

PROMPT_6_3 = """In MEVO_HOL.ANALYTICS, add a custom tool to the agent:

1. Create a UDF:

CREATE OR REPLACE FUNCTION MEVO_HOL.ANALYTICS.FILL_RATE_RECOVERY(
    current_ordered FLOAT, current_shipped FLOAT, target_fill_rate FLOAT, next_period_ordered FLOAT)
RETURNS VARCHAR
COMMENT = 'Fill rate needed next period so the 2-period combined fill rate meets the target'
AS
$$
  CASE
    WHEN next_period_ordered <= 0 THEN 'Next period order volume must be greater than zero.'
    WHEN (target_fill_rate * (current_ordered + next_period_ordered) - current_shipped) / next_period_ordered > 1
      THEN 'Not recoverable next period: even 100% fill leaves the combined rate at '
           || TO_VARCHAR(ROUND((current_shipped + next_period_ordered) / (current_ordered + next_period_ordered) * 100, 1)) || '%.'
    ELSE 'Required fill rate next period: '
         || TO_VARCHAR(ROUND(GREATEST(0, (target_fill_rate * (current_ordered + next_period_ordered) - current_shipped) / next_period_ordered) * 100, 1))
         || '% (must ship ' || TO_VARCHAR(CEIL(GREATEST(0, target_fill_rate * (current_ordered + next_period_ordered) - current_shipped))) || ' of '
         || TO_VARCHAR(next_period_ordered) || ' units).'
  END
$$;

2. Recreate MEVO_FILL_RATE_AGENT with FILL_RATE_RECOVERY as an additional generic tool (keep the existing tools and instructions). Describe it as: use when someone asks what fill rate is needed to get a customer back to target; get the current month's ordered and shipped units and the customer's target from the semantic view first.

3. Test with: "Based on Keystone Fleet Parts' November results, if they order about 3,000 units in December, what fill rate do we need to bring their two-month fill rate back to their 95% target? Is it even possible, and what does their contract say happens if we stay below target?"

Execute all SQL."""

render_prompt("Prompt 6.3", "Agent with a Custom Recovery Tool", PROMPT_6_3)
render_expected("The agent calls Analyst, then FILL_RATE_RECOVERY, then Search, and says even 100% in December doesn't get Keystone back to 95%.")
render_troubleshoot([
    ("Agent creation fails on the tool spec", "Ask: *Show the CREATE AGENT error and fix the tool_resources section.*"),
    ("Agent answers without numbers", "The semantic view must exist (Session 3). Run the Session 3 check."),
    ("Agent never calls the UDF", "Ask it directly: *Use the FILL_RATE_RECOVERY tool for this.*"),
])

render_explanation("What this prompt does", """
The agent now **chains tools**: it pulls Keystone's November ordered and shipped units from Analyst, calls your UDF, then uses Search for the contract's escalation clause.

Expect a sobering answer: **even a perfect month doesn't get Keystone back to 95% on a two-month basis**, and three consecutive months
below target lets them re-source without penalty. That's the moment to expedite hub assemblies and call the account.
This is how Mevotech-specific business rules (allocation, credits, expedite cost) become things the agent can actually do.
""")

render_check("""Check Session 6, change nothing: DESCRIBE AGENT MEVO_HOL.ANALYTICS.MEVO_FILL_RATE_AGENT and list its tools. Confirm it has Analyst, Search and FILL_RATE_RECOVERY. PASS or FAIL.""")

render_presenter("""
**Timing:** budget 30 min: about 8 min of slides, then hands-on. Agent answers are slower than SQL; fill the wait by opening the trace in Snowsight (AI & ML, then Agents).

**The line to land:** \"Build it once, govern it once. CoWork, Teams and MCP all call this object.\"
""")

render_key_concepts([
    {"term": "Agent = governed AI endpoint", "definition": "Instructions, tools and grants live in one Snowflake object, and every query runs as the calling user's role."},
    {"term": "Tool routing", "definition": "The orchestrator picks tools from their descriptions. Clear 'when to use / when not to use' descriptions are the biggest accuracy lever."},
    {"term": "Custom tools", "definition": "UDFs and stored procedures registered as tools. They can be calculations, lookups, or actions like writing an expedite request."},
])

render_what_you_built([
    "MEVO_FILL_RATE_AGENT with Analyst, Search and chart tools",
    "Validated structured, unstructured and mixed questions",
    "FILL_RATE_RECOVERY custom tool chained with Analyst",
])
