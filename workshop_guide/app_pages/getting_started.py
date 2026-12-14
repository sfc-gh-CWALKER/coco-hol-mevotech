import streamlit as st
from pathlib import Path

_STATIC = Path(__file__).parent.parent / "static"


def shot(name: str, caption: str):
    p = _STATIC / name
    if p.exists():
        st.image(str(p), caption=caption, width=420)
    else:
        st.caption(f":material/image: {caption}")


st.title("Getting Started")
st.markdown("Provision a Snowflake trial account and set up Cortex Code in Snowsight and Desktop. Please do this **before** December 16 so the day starts with building, not installing.")

st.warning("""**Everyone signs up on the same setup: Enterprise edition, Microsoft Azure, East US (Virginia).**
Mevotech's production account is on Azure Canada Central. East US (Virginia) is used today because it has every AI feature in the labs (CoCo, Cortex Agents, Cortex Search, ML forecasting, CoWork). Everything you build can be re-pointed at your own account afterwards.""", icon=":material/cloud:")

st.space("small")

st.markdown("#### Step 1: Sign up for a free trial")

with st.container(border=True):
    st.markdown("""
1. Go to **[signup.snowflake.com](https://signup.snowflake.com/?t=8629ac8b122657069780490c28c835e823134298a59c31ee3ba5fcc00d12c58a)** and enter your name and Mevotech email on page 1.
2. **Skip** any optional questions about your role, use case or how you heard about Snowflake. Choose **Skip** or **Continue** without answering.
3. On **Now, let's set up your account (2 / 2)**, fill in:

| Field | Enter / choose |
|---|---|
| Company name | Mevotech |
| Job title | Your title |
| **Snowflake edition** | **Enterprise** |
| **Cloud provider** | **Microsoft Azure** (not AWS, which is the default) |
| **Region** | **East US (Virginia)** |

4. Tick **I have read and agree to the Snowflake Self Service On Demand Terms**, then click **Get started**.
""")
    c1, c2 = st.columns(2)
    with c1:
        shot("signup_default.png", "The default form: AWS, US East (Ohio). Don't keep these.")
    with c2:
        shot("signup_azure_east_us.png", "Correct: Enterprise, Microsoft Azure, East US (Virginia).")

st.space("small")

st.markdown("#### Step 2: Activate your account")

with st.container(border=True):
    st.markdown("""
1. You'll see **Check your inbox!** Snowflake emails you an activation link (it can take a few minutes; check spam).
2. Open the email **Activate your Snowflake account** and click **CLICK TO ACTIVATE**. The link expires in 72 hours.
3. On **Welcome to Snowflake**, choose a **username** (letters and numbers only) and a **password** (14+ characters with a number, an uppercase and a lowercase letter), then click **Get started**.
""")
    c1, c2, c3 = st.columns(3)
    with c1:
        shot("signup_check_inbox.png", "Check your inbox")
    with c2:
        shot("signup_activate_email.png", "The activation email: click CLICK TO ACTIVATE")
    with c3:
        shot("signup_username_password.png", "Choose a username and password")

st.space("small")

st.markdown("#### Step 3: Save your account URL")

with st.container(border=True):
    st.markdown("""
After you log in, Snowsight opens on the homepage. **Copy the URL from your browser's address bar and save it**: it's how you get back to your account all day.
It looks like this, with your own account in place of `el12049`:

`https://app.snowflake.com/east-us.azure/el12049/#/homepage`

Check it contains **east-us.azure**. If it says anything else (for example `us-east-2` or `aws`), you signed up on the wrong cloud or region. Sign up again with the settings in Step 1.

Also note your **account identifier** (bottom-left account menu, then **Connect a tool to Snowflake**). You need it to connect CoCo Desktop in Step 5.
""")

st.space("small")

st.markdown("#### Step 4: Enable cross-region inference")

with st.container(border=True):
    st.markdown("""
Open a SQL worksheet in Snowsight as **ACCOUNTADMIN** and run:

```sql
ALTER ACCOUNT SET CORTEX_ENABLED_CROSS_REGION = 'ANY_REGION';
```
""")

st.space("small")

st.markdown("#### Step 5: Open Cortex Code (Desktop, Snowsight, or both)")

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

**Best for:** notebooks (Session 5), Semantic Studio (Session 3), CoWork (Session 7), and Dashboards and Streamlit in Workspaces (Session 8). There's nothing to install.
""")

st.info("Every prompt in this guide works in either surface. Where a step differs, the session page tells you.", icon=":material/info:")

st.space("small")

st.markdown("#### Free trial details")

col1, col2, col3 = st.columns(3)
col1.metric("Duration", "30 days", help="Free trial duration from activation")
col2.metric("Credits", "$400", help="Complimentary Snowflake credits included")
col3.metric("Credit card", "Not required", help="No payment method needed to start")

st.caption("The trial has more than enough credits for the full day, and everything you build stays in the account for you to keep exploring afterwards.")
