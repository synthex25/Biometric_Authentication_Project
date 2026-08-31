"""BioSecure application entry point: configuration, state, and navigation."""
import streamlit as st

from config.settings import DEFAULT_THRESHOLD, PROJECT_NAME, PROJECT_TITLE
from modules.authentication import render_authentication
from modules.dashboard import render_biometric_data, render_dashboard
from modules.distribution_analysis import render_distribution_analysis
from modules.final_results import render_final_results
from modules.probability_analysis import render_probability_analysis
from modules.rare_event_modeling import render_rare_event_modeling
from modules.statistical_validation import render_statistical_validation

st.set_page_config(page_title=PROJECT_NAME, page_icon="🔐", layout="wide", initial_sidebar_state="expanded")
st.markdown("""<style>
.main { background:#fff; } h1,h2,h3 { color:#173b6c; }
.project-title {font-size:42px;font-weight:800;color:#173b6c;margin-bottom:5px}
.project-subtitle {font-size:20px;color:#68809e;margin-bottom:35px}
section[data-testid="stSidebar"] {background:#f5f8fc}
.sidebar-logo {font-size:30px;font-weight:800;color:#173b6c}
.sidebar-subtitle {font-size:16px;color:#68809e;line-height:1.5}
.info-card {background:#f6f9fd;border:1px solid #d9e3ef;border-radius:15px;padding:20px;margin:15px 0 25px;color:#536d89;line-height:1.7}
.section-title {font-size:28px;font-weight:750;color:#173b6c;margin:28px 0 15px}
</style>""", unsafe_allow_html=True)

if "dataset" not in st.session_state:
    st.session_state.dataset = None
if "threshold" not in st.session_state:
    st.session_state.threshold = DEFAULT_THRESHOLD
if "locked_threshold" not in st.session_state:
    st.session_state.locked_threshold = None

with st.sidebar:
    st.markdown('<div class="sidebar-logo">🔐 BioSecure</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-subtitle">Probabilistic Biometric<br>Authentication</div>', unsafe_allow_html=True)
    st.divider()
    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Biometric Data",
            "Probability Analysis",
            "Distribution Analysis",
            "Discrete & Rare-Event Modeling",
            "Authentication",
            "Statistical Validation",
            "Final Results",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Micro Project 04 · Team 4\n\nAcademic Year 2025–2026")

st.markdown(f'<div class="project-title">🔐 {PROJECT_NAME}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="project-subtitle">{PROJECT_TITLE}</div>', unsafe_allow_html=True)

if page == "Dashboard":
    render_dashboard()
elif page == "Biometric Data":
    render_biometric_data()
elif page == "Probability Analysis":
    render_probability_analysis()
elif page == "Distribution Analysis":
    render_distribution_analysis()
elif page == "Discrete & Rare-Event Modeling":
    render_rare_event_modeling()
elif page == "Authentication":
    render_authentication()
elif page == "Statistical Validation":
    render_statistical_validation()
elif page == "Final Results":
    render_final_results()
