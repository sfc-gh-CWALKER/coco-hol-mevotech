import streamlit as st
from components import render_session_header, render_prompt, render_explanation, render_technologies_used, render_key_concepts, render_what_you_built

render_session_header(5, "Cortex Search", "1:10 PM", "15 min", "MEVO_KNOWLEDGE_SEARCH over contracts, short-ship case notes and supplier delay reports")

render_technologies_used([
    {"name": "Cortex Search Service", "description": "A managed hybrid search engine (vector + keyword + reranking) created with one SQL statement. It embeds, indexes and refreshes automatically.", "icon": "search"},
    {"name": "RAG (Retrieval Augmented Generation)", "description": "Retrieve the most relevant documents, then have an LLM answer only from them, with citations.", "icon": "hub"},
    {"name": "SEARCH_PREVIEW", "description": "A SQL function to query a search service, with filters on attributes such as document type or customer.", "icon": "preview"},
])

PROMPT_5_1 = """In MEVO_HOL.ANALYTICS:

1. First, create a unified text table for search called MEVO_KNOWLEDGE_BASE (columns: DOC_ID, DOC_TYPE, CONTENT, METADATA_CATEGORY, METADATA_PRIORITY, CUSTOMER_ID, DOC_DATE) that combines:
   - MEVO_HOL.BRONZE.CUSTOMER_CONTRACTS: DOC_ID, DOC_TYPE = 'CONTRACT', CONTENT = DOC_TYPE || ': ' || CONTENT, METADATA_CATEGORY = the contract DOC_TYPE, METADATA_PRIORITY = 'High', CUSTOMER_ID, DOC_DATE = EFFECTIVE_DATE
   - MEVO_HOL.BRONZE.SHORT_SHIP_CASE_NOTES: DOC_ID = CASE_ID, DOC_TYPE = 'CASE_NOTE', CONTENT = 'SKU ' || SKU || ' order ' || ORDER_ID || ': ' || CASE_NOTE, METADATA_CATEGORY = REASON_CODE, METADATA_PRIORITY = PRIORITY, CUSTOMER_ID, DOC_DATE = CASE_DATE
   - MEVO_HOL.BRONZE.SUPPLIER_DELAY_REPORTS: DOC_ID = REPORT_ID, DOC_TYPE = 'SUPPLIER_REPORT', CONTENT = REPORT_TEXT, METADATA_CATEGORY = SUPPLIER_ID, METADATA_PRIORITY = 'Medium', CUSTOMER_ID = NULL, DOC_DATE = PROMISED_DATE

2. Then create a Cortex Search Service:
   CREATE OR REPLACE CORTEX SEARCH SERVICE MEVO_KNOWLEDGE_SEARCH
     ON content
     ATTRIBUTES metadata_category, metadata_priority, doc_type, customer_id
     WAREHOUSE = MEVO_WH
     TARGET_LAG = '1 hour'
     EMBEDDING_MODEL = 'snowflake-arctic-embed-l-v2.0'
     AS (
       SELECT doc_id, doc_type, content, metadata_category, metadata_priority, customer_id, doc_date
       FROM MEVO_KNOWLEDGE_BASE
     );

Execute all SQL. Then verify with SHOW CORTEX SEARCH SERVICES."""

render_prompt("Prompt 5.1", "Create the Cortex Search Service", PROMPT_5_1)

render_explanation("What this prompt does", """
Puts the "why" behind the numbers into one searchable corpus: **contract terms** (what we promised), **case notes** (what customers experienced),
and **supplier reports** (what's coming). The search service re-indexes automatically as new notes land.
""")

PROMPT_5_2 = """In MEVO_HOL.ANALYTICS, query MEVO_KNOWLEDGE_SEARCH using SEARCH_PREVIEW:

1. "fill rate penalty credit below target" filtered to doc_type = 'CONTRACT'
2. "hub assembly shipment held at port supplier delay" (no filter)
3. "customer frustrated considering another supplier" filtered to doc_type = 'CASE_NOTE'
4. "allocation priority when stock is insufficient"

Execute all searches and show the top 3 results for each, with doc_id and doc_type."""

render_prompt("Prompt 5.2", "Query the Search Service", PROMPT_5_2)

render_explanation("What each search tests", """
1. **Filtered semantic search**: finds penalty clauses even when the wording differs ("credit" vs "penalty")
2. **Cross-document search**: returns both case notes and supplier reports about the Pune delay
3. **Sentiment-style retrieval**: surfaces churn-risk language in case notes, which is the reputation risk for non-contracted customers
4. **Policy lookup**: the internal allocation policy that explains ALLOCATION short-ship reasons
""")

PROMPT_5_3 = """In MEVO_HOL.ANALYTICS, implement a RAG pattern:

1. Question: "What are the fill-rate penalty terms in Keystone Fleet Parts Co.'s contract, and what short-ship problems has Keystone reported recently?"

2. Retrieve the top 8 documents from MEVO_KNOWLEDGE_SEARCH using the full question as the search query, filtered to customer_id = 'C-1004', then pass them to SNOWFLAKE.CORTEX.COMPLETE() with instructions to answer ONLY from the provided documents, cite doc_ids, and structure the answer as: 1) Contract obligations and penalty terms, 2) Recent short-ship issues and root causes, 3) Escalation triggers we are close to, 4) Recommended actions.

Use claude-sonnet-4-6 as the model. Execute and show the RAG response."""

render_prompt("Prompt 5.3", "RAG: Contract + Case Notes for Keystone", PROMPT_5_3)

render_explanation("What this prompt does", """
Implements the full **RAG** pattern on unstructured text: retrieve, then generate a grounded, cited answer.
Notice the contract escalation clause: **three consecutive months below target lets Keystone re-source without penalty**.
That's the business risk behind the number in Gold.
""")

render_key_concepts([
    {"term": "Hybrid search", "definition": "Combines semantic (vector) similarity with keyword matching and reranking. It works better than either alone on business text."},
    {"term": "Attributes and filters", "definition": "Columns declared as ATTRIBUTES can be filtered at query time, e.g. only CONTRACT documents or only one customer."},
    {"term": "Grounded generation", "definition": "Instructing the LLM to answer only from retrieved documents and cite them, which reduces hallucination."},
])

render_what_you_built([
    "MEVO_KNOWLEDGE_BASE: 85 contract, case-note and supplier documents",
    "MEVO_KNOWLEDGE_SEARCH: hybrid search service with filters",
    "A RAG answer on Keystone's contract risk with citations",
])
