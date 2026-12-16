import streamlit as st
from pathlib import Path

_STATIC = Path(__file__).parent.parent / "static"


def shot(name: str, caption: str):
    p = _STATIC / name
    if p.exists():
        st.image(str(p), caption=caption, width=420)
    else:
        st.caption(f":material/image: {caption}")


from components import render_hero, render_trial_link

render_hero(
    "Before December 16 · 15 minutes",
    "Getting Started",
    "Create your Snowflake trial and connect Cortex Code, so the day starts with <b>building, not installing</b>.",
    ["1️⃣ Sign up (Enterprise, Azure East US)", "2️⃣ Activate + username", "3️⃣ Save your account URL", "4️⃣ Turn on cross-region AI", "5️⃣ Connect CoCo Desktop"],
)

render_trial_link()

st.warning("""**Everyone signs up on the same setup: Enterprise edition, Microsoft Azure, East US (Virginia).**
Mevotech's production account is on Azure Canada Central. East US (Virginia) is used today because it has every AI feature in the labs (CoCo, Cortex Agents, Cortex Search, ML forecasting, CoWork). Everything you build can be re-pointed at your own account afterwards.""", icon=":material/cloud:")

st.space("small")

st.markdown("#### Step 1: Sign up for a free trial")

with st.container(border=True):
    shot("signup_page1.png", "Page 1 of 2: name, work email, why you're signing up, then Continue")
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

Also note your **account identifier**. You need it to connect CoCo Desktop in Step 5:
1. Click **your name** in the bottom-left corner of Snowsight.
2. Choose **Connect a tool to Snowflake**.
3. Copy the **Account identifier** (it looks like `ORGNAME-ACCOUNTNAME`). Also note your **login name** (the username you just created).
""")
    shot("snowsight_connect_tool_menu.png", "Click your name (bottom left), then Connect a tool to Snowflake")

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

st.markdown("**CoCo Desktop is the main path today. CoCo in Snowsight is the backup:** every lab can be finished in the browser if Desktop won't install or connect.")

st.html("""<div style="display:flex;gap:14px;align-items:center;background:#EAF2FA;border-left:6px solid #2B75BB;border-radius:10px;padding:12px 16px;margin:4px 0 12px">
<div style="font-size:1.5rem">🌐</div><div style="color:#24282B"><div style="font-weight:800;color:#1B5A94">Can't install CoCo Desktop? You can still do every lab.</div>
Use <b>CoCo in Snowsight</b> (second tab below). In Lab 1, Steps 0 to 3 each have a <b>"No CoCo Desktop?"</b> box with the browser version:
a workspace folder instead of a laptop folder, a personal skill called with <b>/</b>, and read-only chats instead of the hook. From Lab 1 Step 4 on, every prompt works as written.</div></div>""")

tab_desktop, tab_ui = st.tabs([":material/laptop_mac: CoCo Desktop", ":material/web: CoCo in Snowsight"])

with tab_desktop:
    st.markdown("""
1. Install **Cortex Code Desktop** using the download link in the pre-workshop email from your Snowflake team.
2. **Create a connection to your trial account.** CoCo Desktop doesn't know about your new account until you add it. On first launch (or from the connection picker at the bottom of the window, then **Add connection**), the **Sign in to Snowflake** form opens:

| Field | Enter |
|---|---|
| **Account identifier** | The identifier you copied in Step 3 (`ORGNAME-ACCOUNTNAME`) |
| **Connection name** | Leave blank (auto-generated) or type `mevotech-trial` |
| **Username** | The username you created at activation |
| **Authentication** | Change **Local OAuth** to **Password** |
| **Password** | Your trial password |

3. Click **Sign in**. The bottom of CoCo Desktop should now show your trial account.
4. Set the role to **ACCOUNTADMIN** and run a test prompt: `What account, role and warehouse am I connected to?`

**Best for:** skills, plugins and hooks in a local folder, and loading the local CSV files (Lab 1, Steps 0 to 3).
""")
    c1, c2 = st.columns(2)
    with c1:
        shot("coco_connection_form.png", "The Sign in to Snowflake form (default: Local OAuth)")
    with c2:
        shot("coco_connection_password.png", "Change Authentication to Password and enter your password")

with tab_ui:
    st.markdown("""
1. Log in to Snowsight and open **Cortex Code** from the left navigation (or the CoCo panel in **Projects, then Workspaces**).
2. Make sure the role is **ACCOUNTADMIN** and the warehouse is set.
3. Run the same test prompt: `What account, role and warehouse am I connected to?`

**Best for:** notebooks (Lab 2), Semantic Studio (Lab 1 Step 4), CoWork (Lab 1 Step 7), and Dashboards (Lab 3). There's nothing to install.

**Can't install CoCo Desktop?** No problem: you can do **every lab in CoCo in Snowsight**. Lab 1 Steps 0 to 3 have a **No CoCo Desktop?** box with the Snowsight version (workspace folder instead of a laptop folder, a personal skill called with `/`, and read-only chats instead of the hook). Everything from Lab 1 Step 4 onwards works as written.
""")

st.info("CoCo Desktop is the main path today, and CoCo in Snowsight is the backup. Every lab can be finished in either. Where a step differs, look for the **No CoCo Desktop?** box under it.", icon=":material/info:")

st.space("small")

st.markdown("#### Free trial details")

col1, col2, col3 = st.columns(3)
col1.metric("Duration", "30 days", help="Free trial duration from activation")
col2.metric("Credits", "$400", help="Complimentary Snowflake credits included")
col3.metric("Credit card", "Not required", help="No payment method needed to start")

st.caption("The trial has more than enough credits for the full day, and everything you build stays in the account for you to keep exploring afterwards.")
