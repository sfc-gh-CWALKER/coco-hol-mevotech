from pathlib import Path

import streamlit as st

from components import is_session_complete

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
    str(_DIR / "static" / "snowflake_full_logo.png"),
    icon_image=str(_DIR / "static" / "snowflake_logo.png"),
)

page = st.navigation(
    {
        "": [
            st.Page("app_pages/home.py", title="Home", icon=":material/home:"),
            st.Page("app_pages/getting_started.py", title="Getting Started", icon=":material/rocket_launch:"),
            st.Page("app_pages/agenda.py", title="Agenda", icon=":material/calendar_today:"),
        ],
        "Morning: Data Engineering": [
            st.Page("app_pages/session_01.py", title=_title(1, "Bronze: Land the Raw Data"), icon=":material/database:"),
            st.Page("app_pages/session_02.py", title=_title(2, "Silver & Gold: Dynamic Tables"), icon=":material/layers:"),
            st.Page("app_pages/session_03.py", title=_title(3, "Notebooks: Python + SQL"), icon=":material/science:"),
        ],
        "Afternoon: AI for the Business": [
            st.Page("app_pages/session_04.py", title=_title(4, "Semantic View"), icon=":material/chat:"),
            st.Page("app_pages/session_05.py", title=_title(5, "Cortex Search"), icon=":material/search:"),
            st.Page("app_pages/session_06.py", title=_title(6, "Cortex Agent"), icon=":material/smart_toy:"),
            st.Page("app_pages/session_07.py", title=_title(7, "CoWork + Governance"), icon=":material/group:"),
            st.Page("app_pages/session_08.py", title=_title(8, "Dashboards & Apps"), icon=":material/dashboard:"),
            st.Page("app_pages/session_09.py", title=_title(9, "Skills & Plugins"), icon=":material/extension:"),
        ],
        "Wrap-up": [
            st.Page("app_pages/showcase.py", title="Wrap-up & Next Steps", icon=":material/star:"),
        ],
    },
    position="sidebar",
)

page.run()
