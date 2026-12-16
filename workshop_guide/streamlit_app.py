from pathlib import Path

import streamlit as st

import importlib

import components

# Streamlit Cloud keeps imported modules across code updates; reload so new helpers are always available.
importlib.reload(components)
from components import inject_brand, is_session_complete

_DIR = Path(__file__).parent


def _title(session_num: int, label: str) -> str:
    check = " :green[:material/check_circle:]" if is_session_complete(session_num) else ""
    return f"{session_num}. {label}{check}"


st.set_page_config(
    page_title="Mevotech Fill Rate Intelligence Lab",
    page_icon=":material/local_shipping:",
    layout="wide",
)

st.logo(
    str(_DIR / "static" / "mevotech_logo.png"),
    icon_image=str(_DIR / "static" / "snowflake_logo.png"),
    size="large",
)
inject_brand()
with st.sidebar:
    st.caption("Fill Rate Intelligence Lab · Mevotech x Snowflake · Dec 16, 2026")

page = st.navigation(
    {
        "": [
            st.Page("app_pages/home.py", title="Home", icon=":material/home:"),
            st.Page("app_pages/getting_started.py", title="Getting Started", icon=":material/rocket_launch:"),
            st.Page("app_pages/agenda.py", title="Agenda", icon=":material/calendar_today:"),
        ],
        "Hands-on labs": [
            st.Page("app_pages/lab_1.py", title="Lab 1: Build the Fill-Rate Assistant", icon=":material/smart_toy:"),
            st.Page("app_pages/lab_3.py", title="Lab 2: Dashboard & the 94% Answer (before lunch)", icon=":material/dashboard:"),
            st.Page("app_pages/lab_2.py", title="Lab 3: Predict Next Quarter's Sales (afternoon)", icon=":material/trending_up:"),
        ],
        "Reference modules (deep dives)": [
            st.Page("app_pages/session_01.py", title=_title(1, "CoCo, Skills & Plugins"), icon=":material/extension:"),
            st.Page("app_pages/session_02.py", title=_title(2, "Land & Prepare the Data"), icon=":material/database:"),
            st.Page("app_pages/session_03.py", title=_title(3, "Semantic Views"), icon=":material/chat:"),
            st.Page("app_pages/session_04.py", title=_title(4, "Cortex Search"), icon=":material/search:"),
            st.Page("app_pages/session_05.py", title=_title(5, "Notebooks, Python & ML"), icon=":material/science:"),
            st.Page("app_pages/session_06.py", title=_title(6, "Cortex Agent"), icon=":material/support_agent:"),
            st.Page("app_pages/session_07.py", title=_title(7, "CoWork + Governance"), icon=":material/group:"),
            st.Page("app_pages/session_08.py", title=_title(8, "Dashboards & Apps"), icon=":material/dashboard:"),
        ],
        "Wrap-up": [
            st.Page("app_pages/showcase.py", title="Wrap-up & Next Steps", icon=":material/star:"),
        ],
    },
    position="sidebar",
)

page.run()
