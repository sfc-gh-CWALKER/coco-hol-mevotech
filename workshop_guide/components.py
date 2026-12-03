import streamlit as st

SESSION_PROMPTS = {
    1: ["Prompt 1.1", "Prompt 1.2", "Prompt 1.3"],
    2: ["Prompt 2.1", "Prompt 2.2", "Prompt 2.3", "Prompt 2.4"],
    3: ["Prompt 3.1", "Prompt 3.2", "Prompt 3.3", "Prompt 3.4"],
    4: ["Prompt 4.1", "Prompt 4.2", "Prompt 4.3"],
    5: ["Prompt 5.1", "Prompt 5.2", "Prompt 5.3"],
    6: ["Prompt 6.1", "Prompt 6.2", "Prompt 6.3"],
    7: ["Prompt 7.1", "Prompt 7.2"],
    8: ["Prompt 8.1", "Prompt 8.2"],
    9: ["Prompt 9.1", "Prompt 9.2", "Prompt 9.3", "Prompt 9.4", "Prompt 9.5"],
}


def _done_store() -> dict:
    if "_done" not in st.session_state:
        st.session_state["_done"] = {}
    return st.session_state["_done"]


def _prompt_key(prompt_id: str) -> str:
    return prompt_id.replace(" ", "_").replace(".", "_")


def _on_toggle(prompt_id: str):
    key = _prompt_key(prompt_id)
    _done_store()[key] = st.session_state[f"_cb_{key}"]


def is_session_complete(session_num: int) -> bool:
    prompts = SESSION_PROMPTS.get(session_num, [])
    store = _done_store()
    return len(prompts) > 0 and all(
        store.get(_prompt_key(p), False) for p in prompts
    )


def render_prompt(prompt_id: str, title: str, prompt_text: str):
    key = _prompt_key(prompt_id)
    cb_key = f"_cb_{key}"
    store = _done_store()
    if cb_key not in st.session_state:
        st.session_state[cb_key] = store.get(key, False)
    with st.container(border=True):
        header_col, check_col = st.columns([5, 1])
        with header_col:
            st.markdown(f"#### :material/terminal: {prompt_id} - {title}")
        with check_col:
            st.checkbox(
                "Done",
                key=cb_key,
                on_change=_on_toggle,
                args=(prompt_id,),
            )
        st.caption("Copy (icon at the top right of the box), paste into the CoCo chat, press Enter. Approve when CoCo asks to run SQL.")
        st.code(prompt_text, language="text", wrap_lines=True)


def render_step(num: int, title: str, minutes: int | None = None):
    st.markdown(f"#### Step {num}: {title}" + (f" :gray-badge[~{minutes} min]" if minutes else ""))


def render_split(you: list[str], coco: list[str]):
    col1, col2 = st.columns(2)
    with col1.container(border=True):
        st.markdown("##### :material/person: You do")
        for item in you:
            st.markdown(f"- {item}")
    with col2.container(border=True):
        st.markdown("##### :material/smart_toy: CoCo does")
        for item in coco:
            st.markdown(f"- {item}")


def render_new_chat():
    st.info(":material/add_comment: **Start a new CoCo chat for this session** (the **+** at the top of the chat panel). Shorter chats keep CoCo focused.")


def render_whats_happening(text: str):
    st.info(f":material/lightbulb: **What's happening:** {text}")


def render_expected(text: str):
    st.success(f":material/check_circle: **You should see:** {text}")


def render_troubleshoot(rows: list[tuple[str, str]], title: str = "Something different? Fixes"):
    with st.expander(f":material/build: {title}"):
        st.markdown("| If you see | Do this |\n|---|---|\n" + "\n".join(f"| {s} | {f} |" for s, f in rows))


def render_check(prompt_text: str):
    with st.expander(":material/fact_check: Not sure it worked? Ask CoCo to check"):
        st.code(prompt_text, language="text", wrap_lines=True)


def render_catch_up(prompt_text: str):
    with st.expander(":material/fast_forward: Behind or stuck? Catch me up"):
        st.caption("Builds this session's objects in one go so you can keep going with the room.")
        st.code(prompt_text, language="text", wrap_lines=True)


def render_presenter(notes: str):
    with st.expander(":material/record_voice_over: Presenter notes"):
        st.markdown(notes)


def render_explanation(title: str, body: str):
    with st.expander(f":material/school: {title}", expanded=False):
        st.markdown(body)


def render_technology_card(name: str, description: str, icon: str = "widgets"):
    with st.container(border=True):
        st.markdown(f":material/{icon}: **{name}**")
        st.caption(description)


def render_technologies_used(technologies: list[dict]):
    st.markdown("##### :material/build: Technologies used in this session")
    cols = st.columns(min(len(technologies), 3))
    for i, tech in enumerate(technologies):
        with cols[i % len(cols)]:
            render_technology_card(
                tech["name"], tech["description"], tech.get("icon", "widgets")
            )


def render_session_header(
    session_num: int,
    title: str,
    time_range: str,
    duration: str,
    building: str,
):
    st.title(f"Session {session_num}: {title}")
    col1, col2 = st.columns(2)
    col1.markdown(f":material/schedule: **{time_range}** ({duration})")
    col2.markdown(f":material/construction: **Building**: {building}")
    where = WHERE_TO_RUN.get(session_num)
    if where:
        desktop, snowsight = where
        with st.container(border=True):
            st.markdown("**:material/devices: Where to run this session**")
            c1, c2 = st.columns(2)
            c1.markdown(f":blue-badge[CoCo Desktop] {desktop}")
            c2.markdown(f":violet-badge[CoCo in Snowsight] {snowsight}")
    st.space("small")


WHERE_TO_RUN = {
    1: ("Recommended. Reads the CSVs on your laptop and uploads them with PUT for you.",
        "Upload the CSVs to the stage through the Catalog stage browser first, then run the prompts."),
    2: ("Works as-is.", "Works as-is. Open the Dynamic Tables graph in Monitoring alongside the chat."),
    3: ("Can create and run the notebook locally against your account.",
        "Recommended. Use CoCo inside the Workspaces notebook so cells are written in place."),
    4: ("Works as-is.", "Recommended. Semantic Studio opens next to CoCo so you can see the view take shape."),
    5: ("Works as-is.", "Works as-is."),
    6: ("Works as-is.", "Works as-is. Test the agent from AI & ML, then Agents."),
    7: ("Works for the policy and brief prompts.", "Required for the CoWork part of this session."),
    8: ("Used by the facilitator for the App Runtime demo ($snowflake-apps).",
        "Required. Dashboards (/dashboard) and the Streamlit app are built in Workspaces."),
    9: ("Required. Skills, plugins, hooks and subagents are files in a folder on your laptop.",
        "Not used for this session. Watch a neighbour's screen if you don't have Desktop."),
}


def render_key_concepts(concepts: list[dict]):
    st.markdown("##### :material/lightbulb: Key concepts")
    for concept in concepts:
        with st.expander(f"**{concept['term']}**"):
            st.markdown(concept["definition"])


def render_what_you_built(items: list[str]):
    st.markdown("##### :material/check_circle: What you built in this session")
    for item in items:
        st.markdown(f"- :green-badge[Done] {item}")
