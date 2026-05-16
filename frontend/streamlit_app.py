"""
IdeaForge — Streamlit Dashboard
Connects to FastAPI backend at API_BASE (default http://localhost:8000).
"""
import json
import os
import httpx
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://localhost:8000")

st.set_page_config(
    page_title="IdeaForge — Agentic Branding AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.stButton > button { background:#7c6fff; color:white; border:none; border-radius:8px; font-weight:700; }
.stButton > button:hover { background:#6a5eee; }
</style>
""", unsafe_allow_html=True)


def init():
    defaults = dict(phase="idle", session_id=None, concepts=[], approved=set(), package=None, rev_count=0)
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init()


# ── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚡ IdeaForge")
    st.caption("Agentic Branding AI · 11 agents · gpt-4o-mini")
    st.divider()

    product_desc = st.text_area("Product description *",
        placeholder="Describe your product — what it does, who it's for...", height=90)
    category = st.selectbox("Category", [
        "EdTech / Online Learning","FinTech","HealthTech","SaaS / B2B",
        "Consumer App","E-Commerce","FoodTech","CleanTech","HR Tech"])
    target_aud  = st.text_input("Target audience", placeholder="e.g. Professionals aged 25–40")
    competitors = st.text_input("Competitor names", placeholder="e.g. Coursera, Udemy, DataCamp")
    country     = st.selectbox("Country / Region", ["India","USA","Southeast Asia","UK","Middle East","Global"])

    st.markdown("**Brand Tone**")
    tone_cols = st.columns(2)
    tone_opts = ["Intelligent","Warm","Bold","Playful","Minimal","Disruptive","Premium","Empowering"]
    tones = [t.lower() for i, t in enumerate(tone_opts) if tone_cols[i%2].checkbox(t, value=t in ["Intelligent","Warm"], key=f"t{t}")]

    st.markdown("**Desired Emotions**")
    emo_cols = st.columns(2)
    emo_opts = ["Confidence","Progress","Trust","Excitement","Clarity","Innovation"]
    emotions = [e for i, e in enumerate(emo_opts) if emo_cols[i%2].checkbox(e, value=e in ["Confidence","Progress"], key=f"e{e}")]

    st.divider()
    gen_btn = st.button("⚡ Generate Brand Concepts", use_container_width=True,
                        disabled=not product_desc.strip())


# ── MAIN CONTENT ─────────────────────────────────────────────────────────────
st.markdown("# ⚡ IdeaForge")
st.markdown("*11 AI agents · async pipeline · OpenAI gpt-4o-mini*")

if st.session_state.phase == "idle":
    c1, c2, c3 = st.columns(3)
    c1.metric("Agents", "11")
    c2.metric("Parallel agents", "6")
    c3.metric("Avg time", "~30s")
    st.info("Fill the brief on the left and click **Generate Brand Concepts** to start.")
    with st.expander("How the pipeline works"):
        st.markdown("""
| Stage | Agents | Mode |
|-------|--------|------|
| Intake | User Requirement → Product Understanding | Sequential |
| Creative | Naming · Branding · Competitor · Domain · Taglines · Trends | **Parallel** |
| Evaluation | Quality Evaluation | Sequential |
| Review | Human Approval (you) | HITL |
| Output | Final Presentation → PDF + JSON | Sequential |
        """)


# ── GENERATE ─────────────────────────────────────────────────────────────────
if gen_btn and product_desc.strip():
    payload = {
        "product_description": product_desc,
        "business_category":   category,
        "target_audience":     target_aud or "Working professionals",
        "industry":            category,
        "brand_tone":          tones or ["intelligent","warm"],
        "competitor_names":    [c.strip() for c in competitors.split(",") if c.strip()],
        "desired_emotions":    emotions or ["confidence","progress"],
        "country_region":      country,
    }
    with st.spinner("11 agents running asynchronously..."):
        try:
            resp = httpx.post(f"{API_BASE}/generate", json=payload, timeout=120)
            resp.raise_for_status()
            result = resp.json()
            st.session_state.session_id = result["session_id"]
            st.session_state.concepts   = result["concepts"]
            st.session_state.phase      = "approval"
            st.rerun()
        except Exception as e:
            st.error(f"Pipeline error: {e}")


# ── APPROVAL ──────────────────────────────────────────────────────────────────
if st.session_state.phase == "approval" and st.session_state.concepts:
    st.success(f"✓ {len(st.session_state.concepts)} brand concepts ready — review and approve below")

    tabs = st.tabs([f"#{i+1} {c['name']}" for i, c in enumerate(st.session_state.concepts)])

    for i, (tab, concept) in enumerate(zip(tabs, st.session_state.concepts)):
        with tab:
            col1, col2 = st.columns([3,1])
            with col1:
                st.markdown(f"## {concept['name']}")
                st.markdown(f"*{concept.get('archetype','')}*")
            with col2:
                st.metric("Score", f"{concept.get('overall_score','—')}/100")

            st.markdown("**Brand Story**")
            st.markdown(concept.get("brand_story",""))

            tl_col, dm_col = st.columns(2)
            with tl_col:
                st.markdown("**Taglines**")
                for t in concept.get("taglines",[]):
                    st.markdown(f"› *{t}*")
            with dm_col:
                st.markdown("**Domains**")
                for d in concept.get("domains",[]):
                    icon = "✅" if d["available"] else "❌"
                    st.markdown(f"{icon} `{d['domain']}`")

            st.markdown("**Color Palette**")
            swatch_cols = st.columns(len(concept.get("colors",[])) or 1)
            for ci, (sc, sw) in enumerate(zip(swatch_cols, concept.get("colors",[]))):
                sc.markdown(
                    f'<div style="width:36px;height:36px;background:{sw["hex"]};border-radius:6px;margin:auto"></div>'
                    f'<p style="text-align:center;font-size:10px;margin-top:4px">{sw["hex"]}</p>',
                    unsafe_allow_html=True)

            st.markdown("**Score Breakdown**")
            dims = concept.get("score_dimensions",{})
            if dims:
                st.bar_chart(dims)

            approved = i in st.session_state.approved
            label    = "✓ Approved" if approved else "👍 Approve this concept"
            if st.button(label, key=f"appr_{i}", type="primary" if approved else "secondary"):
                if approved:
                    st.session_state.approved.discard(i)
                else:
                    st.session_state.approved.add(i)
                st.rerun()

    st.divider()
    rev_note = st.text_input("Revision note (optional)", placeholder="e.g. 'More playful names, shorter than 6 chars'")
    col_f, col_r = st.columns([3,1])

    with col_f:
        fin_btn = st.button(
            f"✓ Finalize Brand Package ({len(st.session_state.approved)} approved)",
            disabled=len(st.session_state.approved) == 0, use_container_width=True)
    with col_r:
        rev_btn = st.button("↺ Revise", disabled=st.session_state.rev_count >= 3)

    if fin_btn and st.session_state.approved:
        concepts    = st.session_state.concepts
        approved_ids = [concepts[i]["id"] for i in st.session_state.approved if i < len(concepts)]
        with st.spinner("Assembling brand package..."):
            try:
                resp = httpx.post(f"{API_BASE}/approve", json={
                    "session_id":   st.session_state.session_id,
                    "approved_ids": approved_ids,
                }, timeout=60)
                resp.raise_for_status()
                result = resp.json()
                if result.get("status") == "complete":
                    st.session_state.package = result["package"]
                    st.session_state.phase   = "final"
                    st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

    if rev_btn:
        st.session_state.rev_count += 1
        st.rerun()


# ── FINAL PACKAGE ─────────────────────────────────────────────────────────────
if st.session_state.phase == "final" and st.session_state.package:
    pkg = st.session_state.package
    st.balloons()
    st.markdown(f"# 🎉 {pkg['brand_name']}")
    st.markdown(f"### *\"{pkg['tagline']}\"*")
    st.caption(f"Score: {pkg.get('overall_score','')}/100 · {pkg.get('archetype','')} · IdeaForge · gpt-4o-mini")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Brand Story**"); st.markdown(pkg.get("brand_story",""))
        st.markdown("**Taglines**")
        for t in pkg.get("all_taglines",[]): st.markdown(f"› *{t}*")
    with col2:
        st.markdown("**Domains**")
        for d in pkg.get("domains",[]): st.markdown(f"{'✅' if d.get('available') else '❌'} `{d.get('domain','')}`")
        st.markdown("**Hashtag**"); st.markdown(f"`{pkg.get('hashtag','')}`")
        if pkg.get("social_handles"):
            st.markdown("**Social Handles**")
            for p, h in pkg["social_handles"].items(): st.markdown(f"*{p}:* {h}")

    with st.expander("🎨 Logo Style Prompt"): st.markdown(f"*{pkg.get('logo_style_prompt','')}*")
    with st.expander("📢 Launch Campaign"):   st.markdown(pkg.get("campaign_concept",""))
    if pkg.get("content_plan"):
        with st.expander("📅 30-Day Content Plan"):
            for week in pkg["content_plan"]:
                st.markdown(f"**Week {week.get('week')} — {week.get('theme')}**")
                for post in week.get("posts",[]): st.markdown(f"  · {post}")
    with st.expander("📦 JSON Export"): st.json(pkg)

    st.download_button("⬇️ Download Brand Package (JSON)",
        data=json.dumps(pkg, indent=2, default=str),
        file_name=f"brand_package_{pkg['brand_name'].lower()}.json",
        mime="application/json")

    if pkg.get("pdf_path"):
        st.success(f"📄 PDF saved: {pkg['pdf_path']}")

    if st.button("← New Brand Session"):
        for k in ["phase","session_id","concepts","approved","package","rev_count"]:
            del st.session_state[k]
        init()
        st.rerun()
