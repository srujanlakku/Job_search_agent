import streamlit as st
import pandas as pd
import json
import random
from datetime import datetime

from config import get_api_key, get_model_name
from resume_parser import extract_resume_text
from gemini_service import (
    extract_resume_keywords_with_gemini
)
from search_providers import get_enabled_providers
from storage import save_search_history, get_recent_searches
from utils import (
    jobs_to_dataframe, 
    make_keywords_string,
    truncate_text
)
from job_portals import get_portal_names

# --- Page Config ---
st.set_page_config(
    page_title="JOB QUEST: GEMINI AI",
    page_icon="🕹️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Modern Premium Gaming CSS ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Inter:wght@400;500;600;700&family=Rajdhani:wght@500;600;700&display=swap');

    /* Color Palette */
    :root {
        --bg-dark: #09090b;
        --bg-card: #18181b;
        --neon-yellow: #fde047;
        --neon-glow: rgba(253, 224, 71, 0.2);
        --text-main: #fafafa;
        --text-muted: #a1a1aa;
        --border-color: #27272a;
    }

    /* Global Base */
    .main, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-dark);
        color: var(--text-main);
        font-family: 'Inter', sans-serif;
    }

    /* Top-level Layout & Padding */
    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 5rem;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: var(--bg-card);
        border-right: 1px solid var(--border-color);
        padding-top: 2rem;
    }
    [data-testid="stSidebar"] hr {
        border-color: var(--border-color);
        margin: 1.5rem 0;
    }
    
    /* Typography */
    h1, h2, h3, .pixel-font {
        font-family: 'Press Start 2P', cursive !important;
        color: var(--neon-yellow) !important;
        line-height: 1.5;
        text-shadow: 0 0 10px var(--neon-glow);
    }
    
    h1 { font-size: 1.8rem !important; text-align: center; margin-bottom: 0.5rem; }
    h2 { font-size: 1.2rem !important; }
    h3 { font-size: 1rem !important; }

    p, span, label, div {
        font-family: 'Inter', sans-serif;
        color: var(--text-main);
    }

    /* Buttons */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3.5em;
        background-color: var(--neon-yellow);
        color: var(--bg-dark) !important;
        font-family: 'Rajdhani', sans-serif;
        font-size: 1.1rem !important;
        font-weight: 700;
        border: 1px solid var(--neon-yellow);
        box-shadow: 0 4px 14px 0 var(--neon-glow);
        transition: all 0.2s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(253, 224, 71, 0.4);
        background-color: #fef08a;
    }
    
    /* Secondary Action Buttons (e.g. downloads) */
    .stDownloadButton>button {
        background-color: transparent;
        color: var(--neon-yellow) !important;
        border: 1px solid var(--neon-yellow);
        box-shadow: none;
    }
    .stDownloadButton>button:hover {
        background-color: var(--neon-glow);
    }

    /* Inputs & Uploaders */
    input, select, textarea {
        background-color: var(--bg-dark) !important;
        color: var(--text-main) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 6px !important;
        font-family: 'Inter', sans-serif !important;
        transition: border-color 0.2s ease;
    }
    input:focus, select:focus, textarea:focus {
        border-color: var(--neon-yellow) !important;
        box-shadow: 0 0 0 1px var(--neon-yellow) !important;
    }
    
    [data-testid="stFileUploadDropzone"] {
        background-color: var(--bg-card);
        border: 2px dashed var(--border-color);
        border-radius: 12px;
        transition: all 0.3s ease;
    }
    [data-testid="stFileUploadDropzone"]:hover {
        border-color: var(--neon-yellow);
        background-color: var(--neon-glow);
    }

    /* Cards & Expanders */
    .stExpander {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
        overflow: hidden;
        margin-bottom: 1rem;
        transition: border-color 0.2s ease;
    }
    .stExpander:hover {
        border-color: rgba(253, 224, 71, 0.5) !important;
    }
    div[data-testid="stExpanderDetails"] {
        background-color: var(--bg-dark);
        padding: 1.5rem;
    }

    /* Metrics & Dashboard Panels */
    .stMetric {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
        padding: 1.2rem !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        text-align: center;
        transition: transform 0.2s ease;
    }
    .stMetric:hover {
        transform: translateY(-2px);
        border-color: var(--neon-yellow) !important;
    }
    [data-testid="stMetricValue"] {
        color: var(--neon-yellow) !important;
        font-family: 'Rajdhani', sans-serif !important;
        font-weight: 700 !important;
        font-size: 2.5rem !important;
    }
    [data-testid="stMetricLabel"] {
        color: var(--text-muted) !important;
        font-family: 'Press Start 2P', cursive !important;
        font-size: 0.6rem !important;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }

    /* Status / Alerts */
    .stAlert, .stStatusWidget {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
        color: var(--text-main) !important;
    }
    .stAlert [data-testid="markdownContainer"] {
        color: var(--text-main) !important;
    }

    /* Badges / Skill Tags */
    .skill-tag {
        background-color: var(--bg-dark);
        color: var(--neon-yellow);
        border: 1px solid var(--neon-yellow);
        padding: 0.2rem 0.8rem;
        border-radius: 20px;
        font-family: 'Rajdhani', sans-serif;
        font-weight: 600;
        font-size: 0.9rem;
        display: inline-block;
        margin: 0.2rem;
        box-shadow: 0 0 5px var(--neon-glow);
        transition: all 0.2s ease;
    }
    .skill-tag:hover {
        background-color: var(--neon-yellow);
        color: var(--bg-dark);
    }
    
    /* Progress Bars */
    .stProgress > div > div > div > div {
        background-color: var(--neon-yellow) !important;
    }

    /* Custom Layout Utility */
    .hero-subtitle {
        text-align: center;
        color: var(--text-muted);
        font-family: 'Rajdhani', sans-serif;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Session State Initialization ---
if 'resume_text' not in st.session_state:
    st.session_state.resume_text = None
if 'keyword_data' not in st.session_state:
    st.session_state.keyword_data = None
if 'job_results' not in st.session_state:
    st.session_state.job_results = None
if 'jobs_df' not in st.session_state:
    st.session_state.jobs_df = None
if 'user_xp' not in st.session_state:
    st.session_state.user_xp = 0

# --- Sidebar Control Panel ---
with st.sidebar:
    st.markdown("<h2 class='pixel-font' style='text-align:left; font-size: 1rem;'>🎮 SYSTEM LINK</h2>", unsafe_allow_html=True)
    
    with st.expander("🔑 API SETTINGS", expanded=True):
        api_key_input = st.text_input("Gemini API Key", type="password", help="Enter your Google Gemini API Key")
        model_name_input = st.selectbox("AI Model Core", ["gemini-2.0-flash", "gemini-2.5-pro"])
    
    with st.expander("📍 MISSION PREFS", expanded=True):
        location_input = st.text_input("Region", placeholder="e.g. Remote, NY")
        remote_only = st.checkbox("Remote Only", value=True)
    
    with st.expander("⚙️ ADVANCED FILTERS", expanded=False):
        max_jobs = st.slider("Max Quests", min_value=5, max_value=50, value=20)
        results_per_portal = st.slider("Scans per Map", min_value=1, max_value=5, value=2)
        
    st.markdown("---")
    
    # Gamified User Stats
    st.markdown("<h3 class='pixel-font' style='font-size: 0.8rem;'>📊 PLAYER STATS</h3>", unsafe_allow_html=True)
    st.markdown(f"**Current XP:** `{st.session_state.user_xp}`")
    st.markdown("**Streak:** `🔥 3 Days`")
    st.progress(min(st.session_state.user_xp / 1000, 1.0))
    
    st.markdown("---")
    if st.button("🗑️ RESET SESSION"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# --- Hero Section ---
st.markdown("<h1>JOB QUEST</h1>", unsafe_allow_html=True)
st.markdown("<div class='hero-subtitle'>AI-POWERED CAREER DEPLOYMENT SYSTEM v2.0</div>", unsafe_allow_html=True)

# --- Upload Zone ---
if st.session_state.resume_text is None:
    st.markdown("### 1️⃣ INITIALIZE PLAYER PROFILE")
    uploaded_file = st.file_uploader("Drop Resume PDF/DOCX to begin...", type=["pdf", "docx", "txt"])
    
    if uploaded_file:
        with st.status("👾 UPLOADING DATA TO MAINFRAME...", expanded=True) as status:
            try:
                text = extract_resume_text(uploaded_file)
                st.session_state.resume_text = text
                status.update(label="✅ SYNCHRONIZATION COMPLETE!", state="complete")
                st.session_state.user_xp += 50 # Reward XP for upload
                st.rerun()
            except Exception as e:
                st.error(f"❌ UPLOAD CORRUPTED: {e}")
                status.update(label="❌ FAILED", state="error")
else:
    # --- Profile Active State ---
    c1, c2 = st.columns([3, 1])
    with c1:
        st.success("✅ **PROFILE ACTIVE:** Memory banks loaded.")
    with c2:
        if st.button("🔄 UPLOAD NEW"):
            st.session_state.resume_text = None
            st.session_state.keyword_data = None
            st.session_state.job_results = None
            st.rerun()

    # Step 1: AI Analysis
    if st.session_state.keyword_data is None:
        st.markdown("---")
        st.markdown("### 2️⃣ RUN AI DIAGNOSTICS")
        st.info("Analyze your profile to extract core attributes and unlock targeted missions.")
        
        if st.button("▶️ EXECUTE PROFILE ANALYSIS", type="primary"):
            api_key = get_api_key(api_key_input)
            model = get_model_name(model_name_input)
            
            if not api_key:
                st.error("🚨 ACCESS DENIED: Missing API Key.")
            else:
                with st.spinner("🤖 RUNNING NEURAL SCAN..."):
                    try:
                        truncated_text = truncate_text(st.session_state.resume_text)
                        analysis = extract_resume_keywords_with_gemini(truncated_text, api_key=api_key, model=model)
                        if analysis:
                            st.session_state.keyword_data = analysis
                            st.session_state.user_xp += 150 # Reward XP
                            st.rerun()
                        else:
                            st.error("❌ SCAN FAILED. TRY AGAIN.")
                    except Exception as e:
                        st.error(f"❌ SYSTEM ERROR: {e}")

# --- Dashboard: AI Analysis Results ---
if st.session_state.keyword_data:
    kw = st.session_state.keyword_data
    
    st.markdown("---")
    st.markdown("### ⚡ AI COMBAT READINESS")
    
    # Calculate fake health/score based on keyword count
    all_kw = kw.technical_skills + kw.programming_languages + kw.frameworks + kw.databases + kw.cloud_platforms + kw.tools
    health_score = min(len(all_kw) * 5, 98)
    
    m1, m2, m3 = st.columns(3)
    m1.metric("RESUME HEALTH", f"{health_score}%", "Strong")
    m2.metric("XP EARNED", f"+{len(all_kw)*10}", "Skills Extracted")
    m3.metric("RANK", kw.experience_level.upper())
    
    with st.container():
        st.markdown("<br>", unsafe_allow_html=True)
        rc1, rc2 = st.columns([2, 1])
        with rc1:
            st.markdown("**🛡️ CLASS SUMMARY**")
            st.markdown(f"> *{kw.candidate_summary}*")
            
            st.markdown("<br>**🔥 UNLOCKED ABILITIES (KEYWORDS)**", unsafe_allow_html=True)
            tags_html = "".join([f"<span class='skill-tag'>{k}</span>" for k in all_kw])
            st.markdown(tags_html, unsafe_allow_html=True)
            
        with rc2:
            st.markdown("**🎯 OPTIMAL QUEST LINES**")
            for title in kw.possible_job_titles:
                st.markdown(f"- `{title}`")
                
            with st.expander("⚙️ VIEW RAW JSON"):
                st.json(kw.model_dump())
                
    with st.container():
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 🔧 AI DIAGNOSTIC REPORT")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.success("**🌟 RESUME STRENGTHS**")
            if hasattr(kw, 'resume_strengths') and kw.resume_strengths:
                for strength in kw.resume_strengths:
                    st.markdown(f"- {strength}")
            else:
                st.markdown("- None detected.")
        with c2:
            st.warning("**⚠️ MISSING KEYWORDS**")
            if hasattr(kw, 'missing_keywords') and kw.missing_keywords:
                for skill in kw.missing_keywords:
                    st.markdown(f"- {skill}")
            else:
                st.markdown("- None detected.")
        with c3:
            st.info("**📈 ATS IMPROVEMENTS**")
            if hasattr(kw, 'ats_improvement_suggestions') and kw.ats_improvement_suggestions:
                for tip in kw.ats_improvement_suggestions:
                    st.markdown(f"- {tip}")
            else:
                st.markdown("- Resume structure is solid.")

    # Step 2: Search Jobs
    st.markdown("---")
    st.markdown("### 3️⃣ DEPLOY TO FIELD")
    st.info("Uses Google Search Grounding to find verified active missions posted within the last 48 hours.")
    
    if st.button("🚀 INITIATE GLOBAL SCAN", type="primary"):
        api_key = get_api_key(api_key_input)
        model = get_model_name(model_name_input)
        
        if not api_key:
            st.error("🚨 ACCESS DENIED: Requires API Key.")
        else:
            with st.spinner("📡 SCANNING GLOBAL NETWORKS (EST 30-60s)..."):
                try:
                    # Use Search Providers Architecture
                    providers = get_enabled_providers(api_key, model, results_per_portal)
                    default_provider = providers[0] # Gemini
                    
                    job_resp = default_provider.search(
                        st.session_state.keyword_data,
                        location=location_input,
                        remote_only=remote_only,
                        max_jobs=max_jobs
                    )
                    
                    st.session_state.job_results = job_resp
                    st.session_state.jobs_df = jobs_to_dataframe(job_resp.jobs)
                    
                    if not job_resp.jobs:
                        st.warning("⚠️ NO MISSIONS FOUND IN LAST 48H. CHANGE LOCATION OR FILTERS.")
                    else:
                        st.session_state.user_xp += 200 # Big reward
                        # Save to local SQLite
                        save_search_history(
                            st.session_state.keyword_data.candidate_summary,
                            st.session_state.keyword_data.top_search_keywords,
                            [j.model_dump() for j in job_resp.jobs]
                        )
                        st.rerun()
                except Exception as e:
                    st.error(f"❌ RADAR FAILURE: {e}")

# --- Dashboard: Job Results ---
if st.session_state.job_results and st.session_state.jobs_df is not None:
    jr = st.session_state.job_results
    df = st.session_state.jobs_df
    
    st.markdown("---")
    st.markdown("### 🏆 ACTIVE MISSIONS DISCOVERED")
    
    # Mission Filters
    f_col1, f_col2, f_col3 = st.columns(3)
    portal_list = ["All"] + sorted(list(df['portal'].unique()))
    selected_portal = f_col1.selectbox("FILTER BY MAP", portal_list)
    conf_list = ["All", "high", "medium", "low"]
    selected_conf = f_col2.selectbox("MATCH CONFIDENCE", conf_list)
    search_query = f_col3.text_input("QUICK SEARCH", "")

    # Apply Filters
    filtered_df = df.copy()
    if selected_portal != "All":
        filtered_df = filtered_df[filtered_df['portal'] == selected_portal]
    if selected_conf != "All":
        filtered_df = filtered_df[filtered_df['confidence'] == selected_conf]
    if search_query:
        filtered_df = filtered_df[
            filtered_df['job_title'].str.contains(search_query, case=False) | 
            filtered_df['company_name'].str.contains(search_query, case=False)
        ]

    st.markdown(f"**Showing {len(filtered_df)} available drops.**")

    # Render Modern Job Cards
    for idx, row in filtered_df.iterrows():
        # Visual cues for confidence
        if row['confidence'] == 'high':
            conf_color = "#4ade80" # Green
            conf_icon = "🟢"
        elif row['confidence'] == 'medium':
            conf_color = "#facc15" # Yellow
            conf_icon = "🟡"
        else:
            conf_color = "#f87171" # Red
            conf_icon = "🔴"
            
        with st.expander(f"[{row.get('match_score', 0)}%] {conf_icon} {row['job_title']} at {row['company_name']}"):
            col_info, col_action = st.columns([3, 1])
            
            with col_info:
                st.markdown(f"**📍 Sector:** `{row['location']}` | **📡 Portal:** `{row['portal']}` | **🕒 Deployed:** `{row['posted_time']}`")
                st.markdown(f"**📝 Intel:** {row['job_description_summary']}")
                st.markdown(f"**💡 AI Match Logic:** *{row['reason_for_match']}*")
                
                # Render matched keywords as badges
                if isinstance(row['matched_keywords'], str):
                    matched = [k.strip() for k in row['matched_keywords'].split(',')]
                else:
                    matched = row['matched_keywords']
                tags = "".join([f"<span class='skill-tag' style='font-size:0.7rem;'>{k}</span>" for k in matched if k])
                st.markdown(f"**🎯 Required Gear:** {tags}", unsafe_allow_html=True)
                
            with col_action:
                st.markdown(f"<div style='text-align:center; padding-bottom:10px;'>**Match Score**<br><span style='color:{conf_color}; font-size:2rem; font-weight:bold;'>{row.get('match_score', 0)}</span>/100</div>", unsafe_allow_html=True)
                if row['apply_link']:
                    st.link_button("🚀 JOIN QUEST", row['apply_link'], use_container_width=True)
                else:
                    st.button("🚫 NO LINK", disabled=True, use_container_width=True)

    # Export Area
    st.markdown("---")
    st.markdown("### 💾 EXPORT MISSION LOGS")
    d_col1, d_col2, d_col3 = st.columns([1, 1, 2])
    
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    d_col1.download_button(
        "📥 SAVE TO CSV",
        csv,
        "quest_results.csv",
        "text/csv"
    )
    
    json_results = jr.model_dump_json(indent=2)
    d_col2.download_button(
        "📥 SAVE TO JSON",
        json_results,
        "quest_results.json",
        "application/json"
    )
