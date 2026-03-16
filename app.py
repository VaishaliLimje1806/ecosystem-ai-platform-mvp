"""
Ecosystem Platform — immersive startup / investor AI cockpit.
Run: streamlit run app.py
"""
import json
import datetime
import streamlit as st
import pandas as pd

import db
from ai_service import (
    evaluate_startup,
    analyze_pitch,
    suggest_investors_for_startup,
    generate_intro_email,
)

db.init_db()

st.set_page_config(
    page_title="Ecosystem AI Cockpit",
    page_icon="🚀",
    layout="wide",
)

# ---------- GLOBAL STYLING (glassmorphism + gradient) ----------
st.markdown(
    """
    <style>
    /* App background */
    [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle at top left, #0f172a 0, #020617 45%, #000000 100%);
        color: #e5e7eb;
    }
    [data-testid="stHeader"] {
        background: linear-gradient(to right, rgba(15,23,42,0.85), rgba(8,47,73,0.85));
        border-bottom: 1px solid rgba(148,163,184,0.3);
    }
    /* Glass cards */
    .glass-card {
        padding: 1.2rem 1.4rem;
        border-radius: 1.1rem;
        background: linear-gradient(135deg, rgba(15,23,42,0.88), rgba(15,23,42,0.5));
        border: 1px solid rgba(148,163,184,0.35);
        box-shadow: 0 24px 60px rgba(15,23,42,0.9);
        backdrop-filter: blur(18px);
    }
    .metric-label {
        font-size: 0.8rem;
        letter-spacing: .08em;
        text-transform: uppercase;
        color: #9ca3af;
    }
    .metric-value {
        font-size: 2.0rem;
        font-weight: 700;
        color: #e5e7eb;
    }
    .metric-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        background: radial-gradient(circle at top, #22c55e, #16a34a);
        font-size: 0.68rem;
        font-weight: 600;
        color: #022c22;
    }
    .section-title {
        font-size: 1.2rem;
        font-weight: 600;
        letter-spacing: .08em;
        text-transform: uppercase;
        color: #9ca3af;
        margin-bottom: 0.6rem;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 750;
        background: linear-gradient(120deg, #38bdf8, #a855f7, #f97316);
        -webkit-background-clip: text;
        color: transparent;
        margin-bottom: 0.3rem;
    }
    .hero-subtitle {
        font-size: 0.95rem;
        color: #cbd5f5;
        max-width: 620px;
    }
    .chip {
        display: inline-flex;
        align-items: center;
        gap: 0.25rem;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        border: 1px solid rgba(148,163,184,0.5);
        background: radial-gradient(circle at top, rgba(30,64,175,0.9), rgba(15,23,42,0.9));
        font-size: 0.7rem;
        color: #e5e7eb;
        margin-right: 0.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- HERO + GLOBAL METRICS + ACTIVITY FEED ----------
startups = db.list_startups()
investors = db.list_investors()
events = db.list_events()
past_analyses = db.list_pitch_analyses(50)
activity = db.list_activity(25)

col_hero, col_orbit, col_feed = st.columns([2.0, 1.4, 1.6])
with col_hero:
    st.markdown(
        """
        <div class="glass-card">
            <div class="section-title">AI Ecosystem Radar</div>
            <div class="hero-title">Real‑time cockpit for founders & investors</div>
            <div class="hero-subtitle">
                CRUD your ecosystem, stream AI scores for every pitch, and let the platform surface
                who should meet whom. Designed to show architecture, AI reasoning, and data design.
            </div>
            <div style="margin-top:0.8rem;">
                <span class="chip">🧠 LLM‑powered scoring</span>
                <span class="chip">🕸 Founder & investor graph</span>
                <span class="chip">📊 Live evaluations dashboard</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_orbit:
    total_startups = len(startups)
    total_investors = len(investors)
    avg_score = None
    if past_analyses:
        scores = [p["overall_score"] for p in past_analyses if p.get("overall_score") is not None]
        avg_score = round(sum(scores) / len(scores), 1) if scores else None

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="metric-label">PORTFOLIO SNAPSHOT</div>', unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="metric-label">Startups</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-value">{total_startups}</div>', unsafe_allow_html=True)
    with col_b:
        st.markdown('<div class="metric-label">Investors</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-value">{total_investors}</div>', unsafe_allow_html=True)

    st.markdown("---")
    if avg_score is not None:
        st.markdown('<div class="metric-label">Avg. pitch score</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="metric-value">{avg_score}/10</div>'
            '<div class="metric-pill">AI‑scored</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown('<div class="metric-label">Avg. pitch score</div>', unsafe_allow_html=True)
        st.markdown('<div class="metric-value">—</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col_feed:
    # Upcoming events card (frozen on dashboard)
    st.markdown(
        '<div class="glass-card"><div class="metric-label">Upcoming events</div>',
        unsafe_allow_html=True,
    )
    today = datetime.date.today()
    upcoming = []
    for e in events:
        d_str = e.get("event_date") or ""
        try:
            d = datetime.datetime.strptime(d_str, "%Y-%m-%d").date()
        except Exception:
            continue
        if d >= today:
            upcoming.append((d, e))
    upcoming.sort(key=lambda x: x[0])
    if not upcoming:
        st.caption("No upcoming events. Add some in the Events tab.")
    else:
        for d, e in upcoming[:5]:
            days = (d - today).days
            label = "today" if days == 0 else f"in {days} days"
            st.markdown(
                f"**{e['title']}** — {e.get('event_type') or 'Event'}  \n"
                f"<span style='font-size:0.75rem;color:#9ca3af;'>"
                f"{d.isoformat()} · {label}</span>",
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="glass-card" style="margin-top:0.75rem;"><div class="metric-label">Live activity</div>',
        unsafe_allow_html=True,
    )
    if not activity:
        st.caption("No activity yet. Add startups, analyze pitches, or create events.")
    else:
        # show only the two most recent items
        for a in activity[:2]:
            st.markdown(
                f"**{a['event_type']} · {a['entity_type']}** — {a['entity_name']}  \n"
                f"<span style='font-size:0.7rem;color:#9ca3af;'>{a['created_at']}</span><br/>"
                f"<span style='font-size:0.8rem;color:#e5e7eb;'>{a['details'] or ''}</span>",
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["🚀 Startups", "💼 Investors", "📅 Events", "🧠 AI Evaluation", "📊 Pitch Analysis", "🤝 Networking"]
)

# ----- STARTUPS -----
with tab1:
    st.markdown('<div class="section-title">Startup profiles</div>', unsafe_allow_html=True)
    startups = db.list_startups()
    if startups:
        df = pd.DataFrame(startups)
        st.dataframe(df[["name", "stage", "sector", "website"]], use_container_width=True, hide_index=True)
    else:
        st.info("No startups yet. Add one below.")
    with st.expander("Add / Edit / Delete startup"):
        action = st.radio("Action", ["Add new", "Edit", "Delete"], horizontal=True)
        STAGES = ["Pre-seed", "Seed", "Series A", "Series B+", "Bootstrap"]
        SECTORS = ["Fintech", "Healthtech", "SaaS", "Consumer", "Climate", "Deep Tech", "Other"]
        if action == "Add new":
            with st.form("add_startup", clear_on_submit=True):
                name = st.text_input("Name", key="s_name")
                description = st.text_area("Description", key="s_desc")
                stage = st.selectbox("Stage", STAGES, index=0, key="s_stage")
                sector = st.selectbox("Sector", SECTORS, index=len(SECTORS) - 1, key="s_sector")
                website = st.text_input("Website", key="s_web")
                if st.form_submit_button("Save"):
                    if not name.strip():
                        st.error("Name is required.")
                    else:
                        new_id = db.add_startup(name, description or "", stage or "", sector or "", website or "")
                        db.log_activity(
                            "startup_created",
                            "startup",
                            name,
                            f"Stage {stage}, sector {sector}",
                        )
                        st.success("Added.")
                        st.rerun()
        elif action == "Edit":
            if not startups:
                st.info("No startups to edit.")
            else:
                ids = [s["id"] for s in startups]
                pk = st.selectbox(
                    "Select startup",
                    ids,
                    key="edit_startup_pk",
                    format_func=lambda x: next((s["name"] for s in startups if s["id"] == x), str(x)),
                )
                if pk:
                    last = st.session_state.get("edit_startup_last_pk")
                    if pk != last:
                        s = db.get_startup(pk)
                        st.session_state["es_name"] = s["name"] if s else ""
                        st.session_state["es_desc"] = (s.get("description") or "") if s else ""
                        st.session_state["es_stage"] = s.get("stage") if s else STAGES[0]
                        st.session_state["es_sector"] = s.get("sector") if s else SECTORS[-1]
                        st.session_state["es_web"] = s.get("website") if s else ""
                        st.session_state["edit_startup_last_pk"] = pk
                        st.rerun()

                    with st.form("edit_startup"):
                        name = st.text_input("Name", key="es_name")
                        description = st.text_area("Description", key="es_desc")
                        stage = st.selectbox(
                            "Stage",
                            STAGES,
                            index=STAGES.index(st.session_state.get("es_stage"))
                            if st.session_state.get("es_stage") in STAGES
                            else 0,
                            key="es_stage",
                        )
                        sector = st.selectbox(
                            "Sector",
                            SECTORS,
                            index=SECTORS.index(st.session_state.get("es_sector"))
                            if st.session_state.get("es_sector") in SECTORS
                            else len(SECTORS) - 1,
                            key="es_sector",
                        )
                        website = st.text_input("Website", key="es_web")
                        if st.form_submit_button("Update"):
                            if not name.strip():
                                st.error("Name is required.")
                            else:
                                db.update_startup(pk, name, description, stage, sector, website)
                                db.log_activity(
                                    "startup_updated",
                                    "startup",
                                    name,
                                    f"Stage {stage}, sector {sector}",
                                )
                                st.success("Updated.")
                                st.rerun()
        else:
            ids = [s["id"] for s in startups]
            pk = st.selectbox("Select to delete", ids, format_func=lambda x: next((s["name"] for s in startups if s["id"] == x), str(x)), key="del_s")
            if st.button("Delete", type="primary"):
                if pk:
                    s = db.get_startup(pk)
                    db.delete_startup(pk)
                    if s:
                        db.log_activity("startup_deleted", "startup", s["name"], "")
                    st.success("Deleted.")
                    st.rerun()

# ----- INVESTORS -----
with tab2:
    st.markdown('<div class="section-title">Investor discovery</div>', unsafe_allow_html=True)
    investors = db.list_investors()
    if investors:
        df = pd.DataFrame(investors)
        st.dataframe(
            df[["name", "focus_sectors", "check_size", "stage_preference", "contact"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No investors yet. Add one below.")
    with st.expander("Add / Edit / Delete investor"):
        action = st.radio("Action", ["Add new", "Edit", "Delete"], horizontal=True, key="inv_action")
        STAGES = ["Pre-seed", "Seed", "Series A", "Series B+", "Bootstrap"]
        SECTORS = ["Fintech", "Healthtech", "SaaS", "Consumer", "Climate", "Deep Tech", "Other"]
        CHECK_RANGES = ["< $100k", "$100k–$500k", "$500k–$1M", "$1M–$5M", "$5M+"]
        if action == "Add new":
            with st.form("add_inv", clear_on_submit=True):
                name = st.text_input("Name", key="i_name")
                focus_multi = st.multiselect("Focus sectors", SECTORS, key="i_focus_multi")
                check = st.selectbox("Check size range", CHECK_RANGES, index=1, key="i_check")
                stage_pref = st.selectbox("Stage preference", STAGES, index=1, key="i_stage")
                contact = st.text_input("Contact", key="i_contact")
                if st.form_submit_button("Save"):
                    if not name.strip():
                        st.error("Name is required.")
                    else:
                        focus = ", ".join(focus_multi)
                        db.add_investor(name, focus or "", check or "", stage_pref or "", contact or "")
                        db.log_activity(
                            "investor_created",
                            "investor",
                            name,
                            f"Sectors {focus}, check {check}",
                        )
                        st.success("Added.")
                        st.rerun()
        elif action == "Edit":
            if not investors:
                st.info("No investors to edit.")
            else:
                ids = [i["id"] for i in investors]
                pk = st.selectbox(
                    "Select investor",
                    ids,
                    key="edit_investor_pk",
                    format_func=lambda x: next((i["name"] for i in investors if i["id"] == x), str(x)),
                )
                if pk:
                    last = st.session_state.get("edit_investor_last_pk")
                    if pk != last:
                        i = db.get_investor(pk)
                        st.session_state["ei_name"] = i["name"] if i else ""
                        existing_focus = (i.get("focus_sectors") or "").split(",") if i else []
                        existing_focus = [s.strip() for s in existing_focus if s.strip()]
                        st.session_state["ei_focus_multi"] = existing_focus
                        st.session_state["ei_check"] = i.get("check_size") if i else CHECK_RANGES[1]
                        st.session_state["ei_stage"] = i.get("stage_preference") if i else STAGES[1]
                        st.session_state["ei_contact"] = i.get("contact") if i else ""
                        st.session_state["edit_investor_last_pk"] = pk
                        st.rerun()

                    with st.form("edit_inv"):
                        name = st.text_input("Name", key="ei_name")
                        focus_multi = st.multiselect("Focus sectors", SECTORS, key="ei_focus_multi")
                        check = st.selectbox(
                            "Check size range",
                            CHECK_RANGES,
                            index=CHECK_RANGES.index(st.session_state.get("ei_check"))
                            if st.session_state.get("ei_check") in CHECK_RANGES
                            else 1,
                            key="ei_check",
                        )
                        stage_pref = st.selectbox(
                            "Stage preference",
                            STAGES,
                            index=STAGES.index(st.session_state.get("ei_stage"))
                            if st.session_state.get("ei_stage") in STAGES
                            else 1,
                            key="ei_stage",
                        )
                        contact = st.text_input("Contact", key="ei_contact")
                        if st.form_submit_button("Update"):
                            if not name.strip():
                                st.error("Name is required.")
                            else:
                                focus = ", ".join(focus_multi)
                                db.update_investor(pk, name, focus, check, stage_pref, contact)
                                db.log_activity(
                                    "investor_updated",
                                    "investor",
                                    name,
                                    f"Sectors {focus}, check {check}",
                                )
                                st.success("Updated.")
                                st.rerun()
        else:
            ids = [i["id"] for i in investors]
            pk = st.selectbox("Select to delete", ids, format_func=lambda x: next((i["name"] for i in investors if i["id"] == x), str(x)), key="del_i")
            if st.button("Delete", type="primary", key="del_inv_btn"):
                if pk:
                    i = db.get_investor(pk)
                    db.delete_investor(pk)
                    if i:
                        db.log_activity("investor_deleted", "investor", i["name"], "")
                    st.success("Deleted.")
                    st.rerun()

# ----- EVENTS -----
with tab3:
    st.markdown('<div class="section-title">Events</div>', unsafe_allow_html=True)
    events = db.list_events()
    if events:
        df_events = pd.DataFrame(events)
        st.dataframe(
            df_events[["title", "event_date", "event_type", "description"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No events yet.")
    with st.expander("Add / Edit / Delete event"):
        action = st.radio("Action", ["Add new", "Edit", "Delete"], horizontal=True, key="ev_action")
        if action == "Add new":
            with st.form("add_event", clear_on_submit=True):
                title = st.text_input("Title", key="ev_title")
                event_date = st.date_input("Date", key="ev_date")
                event_type = st.text_input("Type", placeholder="e.g. Demo Day", key="ev_type")
                description = st.text_area("Description", key="ev_desc")
                if st.form_submit_button("Add"):
                    if not title.strip():
                        st.error("Title is required.")
                    else:
                        date_str = event_date.isoformat() if isinstance(event_date, datetime.date) else str(event_date)
                        db.add_event(title, date_str, event_type or "", description or "")
                        db.log_activity(
                            "event_created",
                            "event",
                            title,
                            f"{event_type or ''} on {date_str or 'unscheduled'}",
                        )
                        st.success("Added.")
                        st.rerun()
        elif action == "Edit" and events:
            ids = [e["id"] for e in events]
            pk = st.selectbox("Select event", ids, format_func=lambda x: next((e["title"] for e in events if e["id"] == x), str(x)), key="ev_sel")
            if pk:
                last = st.session_state.get("edit_event_last_pk")
                if pk != last:
                    e = next((x for x in events if x["id"] == pk), None)
                    st.session_state["ee_title"] = e.get("title") if e else ""
                    try:
                        st.session_state["ee_date"] = datetime.datetime.strptime(
                            e.get("event_date") or "", "%Y-%m-%d"
                        ).date()
                    except Exception:
                        st.session_state["ee_date"] = datetime.date.today()
                    st.session_state["ee_type"] = e.get("event_type") if e else ""
                    st.session_state["ee_desc"] = e.get("description") if e else ""
                    st.session_state["edit_event_last_pk"] = pk
                    st.rerun()

                with st.form("edit_event"):
                    title = st.text_input("Title", key="ee_title")
                    event_date = st.date_input("Date", key="ee_date")
                    event_type = st.text_input("Type", key="ee_type")
                    description = st.text_area("Description", key="ee_desc")
                    if st.form_submit_button("Update"):
                        if not title.strip():
                            st.error("Title is required.")
                        else:
                            date_str = (
                                event_date.isoformat()
                                if isinstance(event_date, datetime.date)
                                else str(event_date)
                            )
                            db.update_event(pk, title, date_str, event_type, description)
                            db.log_activity(
                                "event_updated",
                                "event",
                                title,
                                f"{event_type or ''} on {date_str or 'unscheduled'}",
                            )
                            st.success("Updated.")
                            st.rerun()
        elif action == "Delete" and events:
            ids = [e["id"] for e in events]
            pk = st.selectbox("Select to delete", ids, format_func=lambda x: next((e["title"] for e in events if e["id"] == x), str(x)), key="del_ev")
            if st.button("Delete event", type="primary", key="del_ev_btn"):
                if pk:
                    e = next((x for x in events if x["id"] == pk), None)
                    db.delete_event(pk)
                    if e:
                        db.log_activity("event_deleted", "event", e["title"], "")
                    st.success("Deleted.")
                    st.rerun()

# ----- AI EVALUATION -----
with tab4:
    st.markdown('<div class="section-title">AI Startup Evaluation</div>', unsafe_allow_html=True)
    startups = db.list_startups()
    startup_options = [None] + [s["id"] for s in startups]
    selected_id = st.selectbox("Select startup (or paste description below)", startup_options, format_func=lambda x: "— Paste description —" if x is None else next((s["name"] for s in startups if s["id"] == x), str(x)))
    description = st.text_area("Startup description (or leave blank to use selected startup)", height=120, key="eval_desc")
    if selected_id and not description:
        s = db.get_startup(selected_id)
        description = (s.get("description") or "") + f"\nStage: {s.get('stage','')}. Sector: {s.get('sector','')}."
    if st.button("Evaluate with AI", type="primary"):
        if not description.strip():
            st.warning("Enter or select a startup with description.")
        else:
            with st.spinner("Evaluating..."):
                try:
                    out = evaluate_startup(description)
                    score = out.get("overall_score", 0)
                    bullets = out.get("feedback_bullets", [])
                    readiness = out.get("readiness_scores", {})
                    col_score, col_radar = st.columns([1, 2])
                    with col_score:
                        st.metric("Overall score", f"{score}/10")
                        st.write("**Feedback:**")
                        for b in bullets:
                            st.markdown(f"- {b}")
                    if readiness:
                        st.write("**Investment readiness radar**")
                        radar_df = pd.DataFrame(
                            {
                                "dimension": list(readiness.keys()),
                                "score": list(readiness.values()),
                            }
                        )
                        st.bar_chart(radar_df.set_index("dimension"))
                    if selected_id:
                        s = db.get_startup(selected_id)
                        db.save_evaluation(selected_id, score, "\n".join(bullets))
                        db.log_activity(
                            "startup_evaluated",
                            "startup",
                            s["name"] if s else f"#{selected_id}",
                            f"Score {score}/10",
                        )
                        st.caption("Saved to database and logged.")
                except Exception as e:
                    st.error(str(e))

# ----- PITCH DECK ANALYSIS -----
with tab5:
    st.markdown('<div class="section-title">Pitch Deck Analysis</div>', unsafe_allow_html=True)
    pitch_text = st.text_area("Paste pitch deck text (or upload PDF later)", height=200, key="pitch_text")
    startups = db.list_startups()
    link_startup_id = st.selectbox("Link to startup (optional)", [None] + [s["id"] for s in startups], format_func=lambda x: "— None —" if x is None else next((s["name"] for s in startups if s["id"] == x), str(x)), key="link_startup")
    if st.button("Analyze pitch deck", type="primary"):
        if not pitch_text.strip():
            st.warning("Paste some pitch text.")
        else:
            with st.spinner("Analyzing..."):
                try:
                    linked = next((s for s in startups if s["id"] == link_startup_id), None) if link_startup_id else None
                    out = analyze_pitch(pitch_text, startup_name=linked["name"] if linked else None)
                    overall = out.get("overall_score", 0)
                    sections = out.get("section_scores", {})
                    suggestions = out.get("improvement_suggestions", [])
                    explain = (out.get("explainability") or {})
                    reasons = explain.get("reasons") or []
                    risks = explain.get("risk_tags") or []
                    improved_pitch = out.get("improved_pitch") or ""
                    st.metric("Overall score", f"{overall}/10")
                    if sections:
                        st.subheader("Section scores")
                        col1, col2, col3, col4, col5 = st.columns(5)
                        for col, (k, v) in zip([col1, col2, col3, col4, col5], list(sections.items())[:5]):
                            col.metric(k.replace("_", " ").title(), f"{v}/10")
                    st.write("**Improvement suggestions:**")
                    for s in suggestions:
                        st.markdown(f"- {s}")
                    if reasons or risks:
                        st.write("**Why this score?**")
                        for r in reasons:
                            st.markdown(f"- {r}")
                        if risks:
                            st.write("**Risk tags:**")
                            st.markdown(", ".join(f"`{r}`" for r in risks))
                    if improved_pitch:
                        st.subheader("AI‑optimized pitch (would score higher)")
                        st.code(improved_pitch, language="markdown")
                    db.save_pitch_analysis(
                        link_startup_id,
                        overall,
                        json.dumps(sections),
                        "\n".join(suggestions),
                        pitch_text[:500],
                    )
                    if linked:
                        db.log_activity(
                            "pitch_analyzed",
                            "startup",
                            linked["name"],
                            f"Score {overall}/10",
                        )
                    else:
                        db.log_activity(
                            "pitch_analyzed",
                            "pitch",
                            "Unlinked pitch",
                            f"Score {overall}/10",
                        )
                    st.success("Analysis saved to database.")
                except Exception as e:
                    st.error(str(e))
    st.subheader("Past analyses")
    past = db.list_pitch_analyses(15)
    if past:
        st.dataframe(pd.DataFrame(past)[["startup_name", "overall_score"]], use_container_width=True, hide_index=True)
    else:
        st.caption("No analyses yet.")

# ----- NETWORKING -----
with tab6:
    st.markdown('<div class="section-title">Founder networking</div>', unsafe_allow_html=True)
    startups = db.list_startups()
    if not startups:
        st.info("Add startups first.")
    else:
        sid = st.selectbox("Select startup", [s["id"] for s in startups], format_func=lambda x: next((s["name"] for s in startups if s["id"] == x), str(x)), key="net_startup")
        invs = db.list_investors()
        if not invs:
            st.info("Add investors to see matches.")
        else:
            if st.button("Suggest investors for this startup"):
                if not sid:
                    st.warning("Select a startup.")
                else:
                    s = db.get_startup(sid)
                    with st.spinner("Matching..."):
                        try:
                            desc = (s.get("description") or "") + f" Stage: {s.get('stage','')}. Sector: {s.get('sector','')}."
                            matches = suggest_investors_for_startup(desc, s.get("sector", ""), s.get("stage", ""), invs)
                            st.session_state["matches"] = matches  # Store matches in session state
                            st.session_state["selected_startup"] = s  # Store selected startup in session state
                            db.log_activity(
                                "match_generated",
                                "startup",
                                s["name"],
                                f"{len(matches)} investor suggestions",
                            )
                        except Exception as e:
                            st.error(str(e))
            # Display matches and email UI outside the button block
            if "matches" in st.session_state and "selected_startup" in st.session_state:
                s = st.session_state["selected_startup"]  # Retrieve startup from session state
                for m in st.session_state["matches"]:
                    inv_obj = next((x for x in invs if x["name"] == m.get("name")), None)
                    st.markdown(f"**{m.get('name', '')}** — {m.get('reason', '')}")
                    if inv_obj:
                        button_key = f"gen_email_{inv_obj['id']}"
                        if st.button(f"Generate warm intro email to {inv_obj['name']}", key=button_key):
                            email = generate_intro_email(s, inv_obj, m.get("reason", ""))
                            st.session_state[f"email_{inv_obj['id']}"] = email
                        email_key = f"email_{inv_obj['id']}"
                        if email_key in st.session_state:
                            st.text_area("Warm intro email", value=st.session_state[email_key], height=200, key=f"intro_text_{inv_obj['id']}")

