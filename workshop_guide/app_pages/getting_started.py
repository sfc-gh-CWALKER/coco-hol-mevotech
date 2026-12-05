import streamlit as st

st.title("Getting Started")
st.markdown("Provision a Snowflake trial account and set up Cortex Code in Snowsight and Desktop. Please do this **before** December 16 so the day starts with building, not installing.")

st.space("small")

st.markdown("#### Step 1: Sign up for a free trial")

with st.container(border=True):
    st.markdown("""
Go to **[signup.snowflake.com](https://signup.snowflake.com/?t=8629ac8b122657069780490c28c835e823134298a59c31ee3ba5fcc00d12c58a)** and register with your Mevotech email.

On the **Choose your Snowflake edition** screen, select:

| Setting | Recommended value |
|---------|-------------------|
| **Cloud provider** | Amazon Web Services (AWS) |
| **Edition** | Enterprise |
| **Region** | US West (Oregon) |

US West (Oregon) has the broadest availability of the AI features used today. Your production account runs on Azure Canada Central;
everything you build here works there too, and the scripts are written to be re-pointed.
""")

st.space("small")

st.markdown("#### Step 2: Activate your account")

with st.container(border=True):
    st.markdown("""
Snowflake emails an **activation link**. Click it, set your password, and log in to Snowsight.

Note your **account identifier** (bottom-left account menu, then **Connect a tool to Snowflake**). You need it in Step 4.

:material/info: The email usually arrives within a few minutes. Check spam if you don't see it.
""")

st.space("small")

st.markdown("#### Step 3: Enable cross-region inference")

with st.container(border=True):
    st.markdown("""
Open a SQL worksheet in Snowsight as **ACCOUNTADMIN** and run:

```sql
ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION';
```
""")

st.space("small")

st.markdown("#### Step 4: Open Cortex Code (Desktop, Snowsight, or both)")

st.markdown("Today you use **both** surfaces. Each session page shows which one fits best. Set up both if you can.")

tab_desktop, tab_ui = st.tabs([":material/laptop_mac: CoCo Desktop", ":material/web: CoCo in Snowsight"])

with tab_desktop:
    st.markdown("""
1. Install **Cortex Code Desktop** using the download link in the pre-workshop email from your Snowflake team.
2. Open it and add a Snowflake connection for your trial account (account identifier, username, and browser or password sign-in).
3. Set the role to **ACCOUNTADMIN** and run a test prompt: `What account, role and warehouse am I connected to?`

**Best for:** skills and plugins in a local folder (Session 1) and loading local CSVs (Session 2).
""")

with tab_ui:
    st.markdown("""
1. Log in to Snowsight and open **Cortex Code** from the left navigation (or the CoCo panel in **Projects, then Workspaces**).
2. Make sure the role is **ACCOUNTADMIN** and the warehouse is set.
3. Run the same test prompt: `What account, role and warehouse am I connected to?`

**Best for:** notebooks (Session 3), Semantic Studio (Session 4), CoWork (Session 7), and Dashboards and Streamlit in Workspaces (Session 8). There's nothing to install.
""")

st.info("Every prompt in this guide works in either surface. Where a step differs, the session page tells you.", icon=":material/info:")

st.space("small")

st.markdown("#### Free trial details")

col1, col2, col3 = st.columns(3)
col1.metric("Duration", "30 days", help="Free trial duration from activation")
col2.metric("Credits", "$400", help="Complimentary Snowflake credits included")
col3.metric("Credit card", "Not required", help="No payment method needed to start")

st.caption("The trial has more than enough credits for the full day, and everything you build stays in the account for you to keep exploring afterwards.")
