import streamlit as st

from components import render_hero

DOCS = "https://docs.snowflake.com/en/LIMITEDACCESS/ml-studio"

render_hero(
    "Coming soon · Private preview",
    "ML Studio: build prediction models without writing code",
    "A guided, point-and-click way to build ML models in Snowsight Workspaces. You describe what you want to predict and pick your data; <b>CoCo does the modelling</b>: it writes the training code, runs it, checks the results and tries again if an attempt fails.",
    ["🧭 Guided form", "🤖 CoCo as the agent", "📄 Saved as a YAML file", "🧪 Experiment Tracking", "📦 Model Registry"],
)

st.warning("**Private preview.** ML Studio is available to selected accounts only and is not intended for production workloads. It isn't in your trial today. Ask your Snowflake account team to join the preview.", icon=":material/science:")

st.markdown("### :material/help: Why this matters for Mevotech")
st.markdown("""Lab 3 showed that the BI team can build and test a forecast in an afternoon. The natural next questions are **predictions**: *will this order ship short?*, *which SKUs will stock out?*, *which customers will miss their contract target?* Those usually need a data scientist to choose algorithms, write Python and manage compute.

**ML Studio removes that barrier.** It's built for analysts who have the data and the question but don't want to write modelling code or manage infrastructure. It suits small teams with limited data science time, like Mevotech's BI, Finance and Supply Chain teams.""")

st.markdown("### :material/route: How it works, in five steps")
c1, c2 = st.columns(2)
with c1:
    with st.container(border=True):
        st.markdown("""**1. Describe the task in plain English**  
For example: *"Predict which order lines will ship short next week so Supply Chain can expedite them."* **Help me write it with CoCo** suggests better descriptions.

**2. Choose the data**  
A table, view or SQL query. ML Studio profiles a sample (up to 10,000 rows) and shows each column's values and histograms.

**3. Pick what to predict and how to score it**  
Choose the target column. ML Studio suggests whether it's **classification** (yes/no, a category) or **regression** (a number), and recommends a metric.""")
with c2:
    with st.container(border=True):
        st.markdown("""**4. Set the effort and compute**  
Name the experiment and model, and choose an effort level: how many attempts CoCo may make (Low 1, Medium 3, High 5, Extra high 10).

**5. Confirm and execute**  
CoCo writes the training script, runs it as an **ML Job**, evaluates it and retries if needed. Runs keep going even if you close the editor.

**Then review**  
The **Result** tab compares scores across runs; the **Agent** tab shows exactly what CoCo did and why.""")

st.markdown("### :material/verified: Why it's safe to hand to analysts")
st.markdown("""| What you get | Why it matters |
|---|---|
| **You stay in control of CoCo's edits** | CoCo can fill in or edit the brief, but every field it changes is marked *Changed*, and you keep or undo it. CoCo never starts a run on its own. |
| **The project is a file** | The brief is saved as a `.ml.yaml` file in your workspace, so it can be versioned in Git and rerun. |
| **Every attempt is recorded** | Each run is logged in **Experiment Tracking** with its metrics, and the training code can be viewed and downloaded. |
| **Models land in the Model Registry** | Each run registers a new model version, ready to use in SQL, the same way Michelle showed this afternoon. |
| **Same governance as everything else** | It runs under your Snowflake role, on your data, inside your account. |""")

st.markdown("### :material/lightbulb: Ideas to try on today's data")
st.markdown("""| Question | Type | Data from today's labs |
|---|---|---|
| Will this order line ship short? | Classification (yes/no) | `MEVO_HOL.GOLD.FACT_ORDER_LINE_FILL` |
| Which SKUs are high risk of stocking out? | Classification (risk tier) | `MEVO_HOL.GOLD.SKU_STOCK_RISK` |
| How many days late will this supplier PO arrive? | Regression (a number) | `MEVO_HOL.SILVER.PURCHASE_ORDERS` |
| Which contracted customers will finish the month below target? | Classification (yes/no) | Gold fill rate by customer and contract |""")
st.caption("These are suggestions to explore once you have preview access, not part of today's labs.")

with st.container(border=True):
    st.markdown("""**:material/compare_arrows: ML Studio and Lab 3: which one when?**

- **Lab 3 (SNOWFLAKE.ML.FORECAST)** forecasts a number **over time**, like monthly sales. ML Studio doesn't do time-series forecasting today.
- **ML Studio** predicts an **outcome for each row**: will it ship short, how late will it be, which risk tier. It supports classification and regression.
- Both run in your account, log to the same Snowflake ML tools, and are driven by CoCo.""")

st.markdown("### :material/info: Good to know")
st.markdown(f"""- **What it uses:** a warehouse and a compute pool your role can use, plus `CREATE EXPERIMENT` and `CREATE MODEL` on the target schema.
- **Cost:** CoCo usage, warehouse queries and compute pool time for training. The effort level limits the number of attempts; it isn't a credit limit.
- **Current limits:** classification and regression only; a run can't be stopped once it starts; CoCo chooses the algorithms (you can guide it in the task description).
- **Docs:** [ML Studio (private preview)]({DOCS})""")
