import streamlit as st

from components import render_hero

DOCS = "https://docs.snowflake.com/en/LIMITEDACCESS/ml-studio"

render_hero(
    "Coming soon · Private preview",
    "ML Studio: prediction models, no code",
    "Describe what you want to predict and pick your data. <b>CoCo builds, tests and retries the model for you.</b>",
    ["🧭 Guided form", "🤖 CoCo does the modelling", "🧪 Every run tracked", "📦 Models in the Registry"],
)

st.warning("**Private preview:** selected accounts only, not for production, and not in today's trial. Ask your Snowflake account team to join.", icon=":material/science:")

st.markdown("### :material/groups: Built for teams like yours")
a, b, c = st.columns(3)
with a, st.container(border=True, height=150):
    st.markdown("**:material/person: Analysts**  \nHave the data and the question, but don't write modelling code.")
with b, st.container(border=True, height=150):
    st.markdown("**:material/group: Small teams**  \nLimited data science time: BI, Finance, Supply Chain.")
with c, st.container(border=True, height=150):
    st.markdown("**:material/bolt: New to ML**  \nA guided path from question to tested model.")

st.markdown("### :material/route: How it works")
steps = [
    (":material/edit_note:", "Describe", "Say what to predict, in plain English. CoCo can help word it."),
    (":material/table:", "Choose data", "Pick a table, view or SQL query. It profiles a sample for you."),
    (":material/target:", "Pick a target", "Choose the column to predict and how to score it."),
    (":material/tune:", "Set effort", "Low 1, Medium 3, High 5 or Extra high 10 attempts."),
    (":material/play_circle:", "Run", "CoCo writes the code, trains, checks and retries."),
]
for col, (icon, title, body) in zip(st.columns(5), steps):
    with col, st.container(border=True, height=170):
        st.markdown(f"**{icon} {title}**  \n{body}")

st.markdown("### :material/verified_user: Why it's safe to hand to analysts")
x, y = st.columns(2)
with x:
    st.markdown("""- **You approve CoCo's edits.** Changed fields are marked; keep or undo.
- **CoCo never starts a run on its own.**
- **The project is a file** (`.ml.yaml`), so it can live in Git.""")
with y:
    st.markdown("""- **Every attempt is logged** in Experiment Tracking, with its code.
- **Every model is registered** in the Model Registry.
- **Same roles and governance** as the rest of your account.""")

st.markdown("### :material/lightbulb: Ideas on today's data")
st.markdown("""| Question | Predicts | Data |
|---|---|---|
| Will this order line ship short? | Yes / no | `GOLD.FACT_ORDER_LINE_FILL` |
| Which SKUs will stock out? | Risk tier | `GOLD.SKU_STOCK_RISK` |
| How many days late will this PO be? | A number | `SILVER.PURCHASE_ORDERS` |
| Which customers will miss their contract target? | Yes / no | Gold fill rate by customer |""")

with st.container(border=True):
    st.markdown("""**:material/compare_arrows: ML Studio vs Lab 3**  
**Lab 3** forecasts a number **over time** (monthly sales). **ML Studio** predicts an **outcome per row** (short or not, how late). It supports classification and regression, not time-series forecasting.""")

with st.expander(":material/info: Good to know: requirements, cost, limits"):
    st.markdown(f"""- **Needs:** a warehouse, a compute pool, and `CREATE EXPERIMENT` / `CREATE MODEL` on the schema.
- **Cost:** CoCo usage + warehouse + compute pool. Effort caps attempts, not credits.
- **Limits:** classification and regression only; a started run can't be stopped; CoCo picks the algorithms (guide it in the description).
- **Docs:** [ML Studio]({DOCS})""")
