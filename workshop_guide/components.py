import html

import streamlit as st

BRAND_BLUE = "#2B75BB"
BRAND_DARK = "#24282B"
BRAND_NAVY = "#1B5A94"
BRAND_AMBER = "#F2A900"

_BRAND_CSS = f"""
<style>
.mv-hero {{
  background: linear-gradient(120deg, {BRAND_DARK} 0%, #323F48 55%, {BRAND_NAVY} 100%);
  border-radius: 14px; padding: 28px 32px 24px; color: #fff; margin-bottom: 18px;
  border-bottom: 5px solid {BRAND_AMBER}; position: relative; overflow: hidden;
}}
.mv-hero:after {{
  content: ""; position: absolute; right: -60px; top: -60px; width: 260px; height: 260px;
  border-radius: 50%; border: 34px solid rgba(43,117,187,.35);
}}
.mv-hero .mv-kicker {{ color: {BRAND_AMBER}; font-weight: 700; letter-spacing: .14em; font-size: .78rem; text-transform: uppercase; }}
.mv-hero h1 {{ color: #fff; font-size: 2.1rem; font-weight: 800; margin: 4px 0 6px; padding: 0; line-height: 1.15; }}
.mv-hero p {{ color: #D9E6F4; font-size: 1.02rem; margin: 0; max-width: 820px; }}
.mv-chips {{ margin-top: 14px; display: flex; flex-wrap: wrap; gap: 8px; position: relative; z-index: 1; }}
.mv-chip {{ background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.25); color: #fff;
  border-radius: 999px; padding: 4px 12px; font-size: .82rem; font-weight: 500; }}
.mv-chip b {{ color: {BRAND_AMBER}; }}
.mv-step {{
  display: flex; align-items: center; gap: 14px; margin: 28px 0 10px; padding: 12px 16px;
  background: #F4F6F9; border-left: 6px solid {BRAND_BLUE}; border-radius: 10px;
}}
.mv-step .mv-num {{
  background: {BRAND_BLUE}; color: #fff; font-weight: 800; font-size: 1.15rem; min-width: 42px; height: 42px;
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
}}
.mv-step .mv-title {{ font-size: 1.3rem; font-weight: 700; color: {BRAND_DARK}; flex: 1; }}
.mv-step .mv-time {{ background: {BRAND_AMBER}; color: {BRAND_DARK}; font-weight: 700; font-size: .8rem;
  border-radius: 999px; padding: 3px 10px; white-space: nowrap; }}
.mv-card {{ border-radius: 10px; padding: 14px 16px; height: 100%; background: #fff;
  border: 1px solid #E3E6EA; border-top: 5px solid var(--c); }}
.mv-card h4 {{ margin: 0 0 6px; padding: 0; font-size: .95rem; letter-spacing: .06em; text-transform: uppercase; color: var(--c); }}
.mv-card div, .mv-card li, .mv-card p {{ font-size: .93rem; line-height: 1.5; color: {BRAND_DARK}; }}
.mv-card ul {{ padding-left: 1.1rem; margin: 0; }}
.mv-card table {{ font-size: .85rem; border-collapse: collapse; margin-top: 6px; }}
.mv-card td, .mv-card th {{ border: 1px solid #E3E6EA; padding: 4px 6px; }}
.mv-sub {{ font-size: 1.12rem; font-weight: 700; color: {BRAND_NAVY}; margin: 22px 0 6px;
  padding-bottom: 4px; border-bottom: 2px solid #E3E6EA; }}
.mv-sub span {{ background: {BRAND_NAVY}; color: #fff; border-radius: 6px; padding: 1px 8px; margin-right: 8px; }}
.mv-clue {{ display: flex; gap: 14px; align-items: flex-start; margin: 18px 0 6px; padding: 14px 18px;
  background: linear-gradient(90deg, #FFF8E5 0%, #FFFFFF 100%); border: 1px solid #F5D88A; border-left: 6px solid {BRAND_AMBER}; border-radius: 10px; }}
.mv-clue .mv-ic {{ font-size: 1.6rem; line-height: 1; }}
.mv-clue .mv-k {{ font-size: .72rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: #9A6B00; }}
.mv-clue .mv-t {{ font-size: .98rem; color: {BRAND_DARK}; line-height: 1.45; margin-top: 2px; }}
.mv-clue .mv-n {{ margin-left: auto; text-align: right; white-space: nowrap; }}
.mv-clue .mv-n b {{ display: block; font-size: 1.5rem; color: {BRAND_DARK}; line-height: 1.1; }}
.mv-clue .mv-n span {{ font-size: .72rem; color: #5F6366; }}
.mv-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 12px; margin: 10px 0 18px; }}
.mv-find {{ background: #fff; border: 1px solid #E3E6EA; border-radius: 12px; padding: 16px; border-top: 6px solid var(--c); display: flex; flex-direction: column; }}
.mv-find .mv-big {{ font-size: 2rem; font-weight: 800; color: var(--c); line-height: 1.05; }}
.mv-find .mv-lab {{ font-size: .78rem; color: #5F6366; margin-bottom: 8px; }}
.mv-find .mv-what {{ font-size: .93rem; color: {BRAND_DARK}; line-height: 1.45; flex: 1; }}
.mv-find .mv-act {{ margin-top: 10px; padding-top: 10px; border-top: 1px dashed #D9D8D6; font-size: .88rem; color: {BRAND_DARK}; }}
.mv-find .mv-who {{ display: inline-block; margin-top: 8px; background: {BRAND_DARK}; color: #fff; font-size: .72rem; font-weight: 700;
  border-radius: 999px; padding: 3px 10px; letter-spacing: .04em; }}
.mv-ba {{ display: grid; grid-template-columns: 1fr 64px 1fr; gap: 0; align-items: stretch; margin: 8px 0 18px; }}
.mv-ba .mv-col {{ border-radius: 12px; padding: 16px 18px; }}
.mv-ba .mv-before {{ background: #F4F4F4; border: 1px solid #D9D8D6; }}
.mv-ba .mv-after {{ background: linear-gradient(135deg, {BRAND_NAVY} 0%, {BRAND_BLUE} 100%); color: #fff; }}
.mv-ba h4 {{ margin: 0 0 10px; padding: 0; font-size: .85rem; letter-spacing: .12em; text-transform: uppercase; }}
.mv-ba .mv-before h4 {{ color: #5F6366; }}
.mv-ba .mv-after h4 {{ color: {BRAND_AMBER}; }}
.mv-ba .mv-row {{ padding: 8px 0; border-bottom: 1px solid rgba(0,0,0,.07); font-size: .93rem; line-height: 1.4; min-height: 52px; }}
.mv-ba .mv-after .mv-row {{ border-bottom: 1px solid rgba(255,255,255,.18); }}
.mv-ba .mv-row:last-child {{ border-bottom: none; }}
.mv-ba .mv-arrow {{ display: flex; align-items: center; justify-content: center; font-size: 2rem; color: {BRAND_AMBER}; font-weight: 800; }}
</style>
"""


def inject_brand():
    st.html(_BRAND_CSS)


def render_hero(kicker: str, title: str, subtitle: str, chips: list[str]):
    chip_html = "".join(f'<span class="mv-chip">{c}</span>' for c in chips)
    st.html(f"""<div class="mv-hero"><div class="mv-kicker">{kicker}</div><h1>{title}</h1>
<p>{subtitle}</p><div class="mv-chips">{chip_html}</div></div>""")


TRIAL_URL = "https://signup.snowflake.com/?t=8629ac8b122657069780490c28c835e823134298a59c31ee3ba5fcc00d12c58a"


def render_trial_link(compact: bool = False):
    """The Winterfest trial signup link, as a button everyone can find."""
    note = "" if compact else (
        '<div style="font-size:.85rem;opacity:.9;margin-top:4px">Choose <b>Enterprise</b>, <b>Microsoft Azure</b>, '
        '<b>East US (Virginia)</b>. Already signed up? Use the account URL from your activation email.</div>')
    st.html(f"""<div style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;background:#24282B;color:#fff;
border-left:6px solid #F2A900;border-radius:12px;padding:14px 18px;margin:6px 0 14px">
<div style="font-size:1.6rem">❄️</div><div style="flex:1;min-width:240px">
<div style="font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:#F2A900;font-weight:700">Your Snowflake trial · Winterfest link</div>
<div style="font-weight:700;font-size:1.05rem">Sign up with this link to create the trial account you'll use all day</div>{note}</div>
<a href="{TRIAL_URL}" target="_blank" style="background:#2B75BB;color:#fff;text-decoration:none;font-weight:700;
padding:10px 18px;border-radius:8px;white-space:nowrap">Start your trial →</a></div>""")
    st.caption(f"Link: {TRIAL_URL}")


def render_sub(label: str, title: str):
    """A sub-section header inside a step, e.g. A / B / C."""
    st.html(f'<div class="mv-sub"><span>{html.escape(label)}</span>{html.escape(title)}</div>')


def render_clue(finding: str, number: str = "", number_label: str = "", icon: str = "🔍"):
    """The 94% investigation: what this step revealed. `finding` may contain <b> tags."""
    n = f'<div class="mv-n"><b>{number}</b><span>{number_label}</span></div>' if number else ""
    st.html(f'<div class="mv-clue"><div class="mv-ic">{icon}</div><div><div class="mv-k">The 94% investigation · what this step revealed</div>'
            f'<div class="mv-t">{finding}</div></div>{n}</div>')


def render_findings(cards: list[dict]):
    """Finding cards: big number, what it means, the action, who acts."""
    body = "".join(
        f'<div class="mv-find" style="--c:{c.get("color", BRAND_BLUE)}"><div class="mv-big">{c["big"]}</div>'
        f'<div class="mv-lab">{c["label"]}</div><div class="mv-what">{c["what"]}</div>'
        f'<div class="mv-act"><b>Action:</b> {c["action"]}</div><div><span class="mv-who">WHO ACTS: {c["who"]}</span></div></div>'
        for c in cards)
    st.html(f'<div class="mv-grid">{body}</div>')


def render_before_after(rows: list[tuple[str, str]]):
    before = "".join(f'<div class="mv-row">{b}</div>' for b, _ in rows)
    after = "".join(f'<div class="mv-row">{a}</div>' for _, a in rows)
    st.html(f'<div class="mv-ba"><div class="mv-col mv-before"><h4>Before today</h4>{before}</div>'
            f'<div class="mv-arrow">➜</div><div class="mv-col mv-after"><h4>After today</h4>{after}</div></div>')


def _md_to_html(text: str) -> str:
    import re
    lines, out, in_list = text.strip().splitlines(), [], False
    for ln in lines:
        s = html.escape(ln.strip())
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
        if s.startswith("- "):
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append(f"<li>{s[2:]}</li>")
            continue
        if in_list:
            out.append("</ul>"); in_list = False
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            out.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
        elif s:
            out.append(f"<p>{s}</p>")
    if in_list:
        out.append("</ul>")
    body = "\n".join(out)
    return re.sub(r"((?:<tr>.*?</tr>\n?)+)", r"<table>\1</table>", body, flags=re.S)


def render_story(why_text: str, how_text: str, means_text: str):
    """Why / How / What it means for Mevotech as three branded cards."""
    cols = st.columns([1, 1.35, 1])
    for col, (label, icon, color, body) in zip(cols, [
        ("Why this step", "❓", BRAND_AMBER, why_text),
        ("How it works", "⚙️", BRAND_BLUE, how_text),
        ("What it means for Mevotech", "🏭", BRAND_DARK, means_text),
    ]):
        col.html(f'<div class="mv-card" style="--c:{color}"><h4>{icon} {label}</h4>{_md_to_html(body)}</div>')

SESSION_PROMPTS = {
    1: ["Prompt 1.1", "Prompt 1.2", "Prompt 1.3", "Prompt 1.4", "Prompt 1.5", "Prompt 1.6"],
    2: ["Prompt 2.1", "Prompt 2.2", "Prompt 2.3", "Prompt 2.4"],
    5: ["Prompt 5.1", "Prompt 5.2", "Prompt 5.3", "Prompt 5.4"],
    3: ["Prompt 3.1", "Prompt 3.2", "Prompt 3.3"],
    4: ["Prompt 4.1", "Prompt 4.2", "Prompt 4.3"],
    6: ["Prompt 6.1", "Prompt 6.2", "Prompt 6.3"],
    7: ["Prompt 7.1"],
    8: ["Prompt 8.1", "Prompt 8.2"],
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
            st.markdown(f"##### :material/terminal: :blue[{prompt_id}] · {title}")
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
    t = f'<span class="mv-time">⏱ ~{minutes} min</span>' if minutes else ""
    chat = '<span class="mv-time" style="background:#24282B;color:#fff" title="Start a new CoCo chat for each step to save credits">💬 New chat</span>'
    st.html(f'<div class="mv-step"><div class="mv-num">{num}</div><div class="mv-title">{html.escape(title)}</div>{chat}{t}</div>')


CREDIT_TIPS = """**:material/savings: Save AI credits: your trial has a limited AI budget.** One long CoCo chat can **use most of it on its own**: CoCo resends the whole conversation with every prompt, so the 100th prompt in a chat costs about 10x the first.

| Do this | Why |
|---|---|
| **Start a new chat for every step** (the **+** at the top of the CoCo panel, or the **💬 New chat** chip on each step) | Keeps each prompt small. The single biggest saving |
| In the **model picker** under the chat box, change **Auto (Balanced)** (the default) to **Auto (Efficient)**, with **low** thinking effort | Efficient routes to lower-cost models. Opus-class models with high effort cost several times more per prompt |
| Skip the **optional** *Look at the output* prompts unless you need them | They're read-only extras |
| Use **MEVO_WH (XSMALL)** everywhere, and don't leave dashboards or notebooks running | Warehouses are a fifth or more of a typical lab's spend |
| If you fall behind, use the step's **Catch me up** prompt in a new chat, instead of debugging in a long chat | One focused prompt instead of many retries |
"""


def render_model_tip():
    """Reminder to switch the CoCo model picker from Auto (Balanced) to Auto (Efficient)."""
    st.warning(":material/tune: **Model picker: switch to Auto (Efficient).** CoCo starts on **Auto (Balanced)**. "
               "Click the model name under the chat box and choose **Auto (Efficient)** (and **low** effort if offered). "
               "Do this in **every** new CoCo chat or panel: CoCo Desktop, the Workspace notebook and the dashboard. "
               "It's the easiest way to make the trial's AI credits last the whole day.")


def render_credit_tips():
    with st.container(border=True):
        st.markdown(CREDIT_TIPS)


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


def render_ui_path(title: str, body: str, prompts: list[tuple[str, str, str]] | None = None, catch_up: str | None = None):
    """Backup path for people without CoCo Desktop: the same step in CoCo in Snowsight."""
    with st.expander(f":material/web: No CoCo Desktop? {title}"):
        st.html('<div style="background:#EAF2FA;border-left:5px solid #2B75BB;border-radius:8px;padding:8px 12px;'
                'font-size:.9rem;color:#1B5A94"><b>CoCo in Snowsight backup path.</b> Same result, in the browser: '
                'open <b>Projects, then Workspaces</b>, then the CoCo panel. Nothing to install.</div>')
        st.markdown(body)
        for pid, ptitle, text in prompts or []:
            render_prompt(pid, ptitle, text)
        if catch_up:
            st.caption(":material/fast_forward: Behind? Snowsight catch-up prompt:")
            st.code(catch_up, language="text", wrap_lines=True)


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
    1: ("Required. AGENTS.md, skills, plugins and hooks are files in a folder on your laptop.",
        "Tour only in Step 1. Watch a neighbour's screen for the rest if you don't have Desktop."),
    2: ("Recommended. Reads the CSVs on your laptop and uploads them with PUT, and uses your Session 1 skill.",
        "Upload the CSVs to the stage through the Catalog stage browser first, then run the prompts without the $skill prefix."),
    5: ("Can create and run the notebook locally against your account.",
        "Recommended. Use CoCo inside the Workspaces notebook so cells are written in place."),
    3: ("Works as-is.", "Recommended. Semantic Studio opens next to CoCo so you can see the view take shape."),
    4: ("Works as-is.", "Works as-is."),
    6: ("Works as-is.", "Works as-is. Test the agent from AI & ML, then Agents."),
    7: ("Works for the policy prompt.", "Required for the CoWork part of this session."),
    8: ("Used by the facilitator for the App Runtime demo ($snowflake-apps).",
        "Required. Dashboards (/dashboard) and the Streamlit app are built in Workspaces."),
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
