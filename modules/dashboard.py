"""Dashboard and biometric data pages."""
import matplotlib.pyplot as plt
import streamlit as st

from data.dataset_generator import generate_biometric_dataset
from utils.calculations import performance_metrics, split_scores
from utils.visualizations import boxplot_scores, similarity_distribution


def render_dashboard():
    """Render the polished landing page using only shared project state."""
    st.markdown("""
    <style>
    .bio-hero {background:linear-gradient(120deg,#112f55,#2463a5);padding:2.2rem 2.4rem;border-radius:20px;color:white;margin:0 0 1.4rem;box-shadow:0 10px 24px rgba(23,59,108,.16)}
    .bio-hero h1 {color:white!important;font-size:2.15rem!important;margin:0 0 .35rem!important}.bio-hero p {margin:0;color:#e6f1ff;font-size:1.08rem}.bio-kicker {font-size:.78rem;letter-spacing:.12em;font-weight:700;color:#b9d9ff;margin-bottom:.7rem}
    .bio-overview {background:#f6f9fd;border:1px solid #d9e3ef;border-radius:16px;padding:1.35rem 1.5rem;height:100%;box-sizing:border-box}.bio-overview h3 {margin:0 0 .55rem!important;font-size:1.1rem}.bio-overview p {margin:0;color:#536d89;line-height:1.65}
    .bio-step {border-left:4px solid #2463a5;background:#f8fbff;border-radius:0 12px 12px 0;padding:1rem;min-height:105px}.bio-step b {color:#173b6c;display:block;margin:.3rem 0}.bio-step span {color:#607991;font-size:.9rem;line-height:1.45}
    .bio-cta {background:#eaf4ff;border:1px solid #bcd8f2;border-radius:16px;padding:1.25rem 1.4rem;margin:1rem 0 1.2rem}.bio-cta b {color:#173b6c;font-size:1.1rem}.bio-cta p {color:#536d89;margin:.35rem 0 0}
    </style>
    <div class="bio-hero"><div class="bio-kicker">AI / ML MICRO PROJECT · TEAM 4</div><h1>BioSecure — Fingerprint Biometric Authentication</h1><p>Probabilistic Modeling of Biometric Recognition Systems Using Statistical Distributions</p></div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.45, 1])
    with left:
        st.markdown("""<div class="bio-overview"><h3>Project Overview</h3><p>A fingerprint verification prototype that compares a query fingerprint with a reference fingerprint through a normalized similarity score. It uses simulated, shared authentication attempts to explore threshold decisions, false acceptances, false rejections, and uncertainty.</p></div>""", unsafe_allow_html=True)
    with right:
        st.markdown("""<div class="bio-overview"><h3>Academic Details</h3><p><b>Team:</b> Team 4<br><b>Micro Project:</b> 04<br><b>Academic Year:</b> 2025–2026<br><b>Domain:</b> AI-based biometric authentication</p></div>""", unsafe_allow_html=True)

    df = st.session_state.dataset
    if df is None:
        st.markdown("""<div class="bio-cta"><b>Ready to begin?</b><p>Generate the fingerprint biometric dataset first. The same dataset will be used across probability, distribution, authentication, and validation pages.</p></div>""", unsafe_allow_html=True)
        st.button("Go to Biometric Data → Generate Fingerprint Dataset", type="primary", use_container_width=True)
        st.info("Select **Biometric Data** in the left sidebar to generate the shared dataset.")
        _dashboard_explanation_sections()
        return

    metrics = performance_metrics(df, st.session_state.threshold)
    accuracy = (metrics["TP"] + metrics["TN"]) / len(df) if len(df) else 0
    st.markdown('<div class="section-title">Key Metrics</div>', unsafe_allow_html=True)
    values = [("Total Samples", len(df)), ("Genuine Samples", int((df.Class == "Genuine").sum())), ("Impostor Samples", int((df.Class == "Impostor").sum())), ("Current Threshold", f"{st.session_state.threshold:.2f}"), ("Accuracy", f"{accuracy:.2%}"), ("FAR", f"{metrics['FAR']:.2%}"), ("FRR", f"{metrics['FRR']:.2%}")]
    for column, (label, value) in zip(st.columns(4) + st.columns(3), values):
        column.metric(label, value)

    genuine, impostor = split_scores(df)
    chart_col, performance_col = st.columns([1.55, 1])
    with chart_col:
        st.subheader("Authentication Performance")
        st.pyplot(similarity_distribution(genuine, impostor, st.session_state.threshold), use_container_width=True)
    with performance_col:
        st.subheader("Threshold Outcome")
        st.metric("True Acceptance Rate", f"{metrics['TAR']:.2%}")
        st.metric("True Rejection Rate", f"{metrics['TRR']:.2%}")
        st.caption(f"At the current threshold of {st.session_state.threshold:.2f}, {metrics['TP']} genuine attempts are accepted and {metrics['TN']} impostor attempts are rejected.")
        st.markdown("""<div class="bio-cta"><b>Dataset is active</b><p>All performance values above are calculated from the current shared simulated fingerprint dataset.</p></div>""", unsafe_allow_html=True)

    _dashboard_explanation_sections()


def _dashboard_explanation_sections():
    """Render static landing-page explanation sections."""
    st.markdown('<div class="section-title">How It Works</div>', unsafe_allow_html=True)
    steps = [("1", "Generate Data", "Create the simulated fingerprint attempt dataset."), ("2", "Analyze Distributions", "Compare genuine and impostor similarity scores."), ("3", "Select Threshold", "Set the acceptance boundary for a score."), ("4", "Authenticate", "Classify a query fingerprint attempt."), ("5", "Statistical Validation", "Assess uncertainty and score separation.")]
    for column, (number, title, description) in zip(st.columns(5), steps):
        with column:
            st.markdown(f'<div class="bio-step"><span>STEP {number}</span><b>{title}</b><span>{description}</span></div>', unsafe_allow_html=True)
    objective, approach = st.columns(2)
    with objective:
        st.markdown('<div class="section-title">Project Objective</div>', unsafe_allow_html=True)
        st.markdown("""<div class="bio-overview"><p>To model fingerprint authentication as a statistical decision problem, measure system operating rates, and show how changing an authentication threshold affects genuine and impostor outcomes.</p></div>""", unsafe_allow_html=True)
    with approach:
        st.markdown('<div class="section-title">Statistical Approach</div>', unsafe_allow_html=True)
        st.markdown("""<div class="bio-overview"><p>Probability distributions, conditional likelihoods, Bayes' theorem, threshold analysis, and statistical validation are used to interpret observed fingerprint similarity scores responsibly.</p></div>""", unsafe_allow_html=True)


def render_biometric_data():
    st.markdown('<div class="section-title">Fingerprint Biometric Data — Step 2</div>', unsafe_allow_html=True)
    st.caption("Simulated Fingerprint Authentication Dataset — each score represents the similarity between a query fingerprint and a stored reference fingerprint. Scores closer to 1.00 indicate greater similarity.")
    c1, c2, c3 = st.columns(3)
    users = c1.number_input("Number of users", 5, 100, 20)
    genuine = c2.number_input("Genuine samples / user", 5, 100, 20)
    impostor = c3.number_input("Impostor samples / user", 5, 100, 20)
    modality = "Fingerprint Verification"
    seed = st.number_input("Random seed", 0, 999999, 42)
    if st.button("Generate biometric dataset", use_container_width=True):
        st.session_state.dataset = generate_biometric_dataset(int(users), int(genuine), int(impostor), int(seed), modality)
        st.success(f"Generated {len(st.session_state.dataset)} records. This is now the shared project dataset.")
    df = st.session_state.dataset
    if df is not None:
        genuine_scores, impostor_scores = split_scores(df)
        c1, c2, c3 = st.columns(3)
        c1.metric("Total attempts", len(df)); c2.metric("Genuine attempts", int((df.Class == "Genuine").sum())); c3.metric("Impostor attempts", int((df.Class == "Impostor").sum()))
        c1, c2, c3 = st.columns(3)
        c1.metric("Unique users", df.User_ID.nunique()); c2.metric("Mean genuine similarity", f"{genuine_scores.mean():.4f}"); c3.metric("Mean impostor similarity", f"{impostor_scores.mean():.4f}")
        st.subheader("Dataset preview"); st.dataframe(df.head(100), use_container_width=True)
        st.subheader("Similarity-score statistics"); st.dataframe(df.groupby("Class")["Similarity_Score"].describe().round(4), use_container_width=True)
        st.download_button("Download dataset as CSV", df.to_csv(index=False).encode(), "biosecure_biometric_dataset.csv", "text/csv", use_container_width=True)
        st.subheader("Genuine vs impostor fingerprint scores"); st.pyplot(similarity_distribution(genuine_scores, impostor_scores, st.session_state.threshold), use_container_width=True)
        st.subheader("Similarity-score spread"); st.pyplot(boxplot_scores(genuine_scores, impostor_scores), use_container_width=True)

        # Plot the existing dataset scores by their original sample number.
        st.subheader("Similarity Score Scatter Plot")
        scatter_figure, scatter_axis = plt.subplots(figsize=(10, 5))
        genuine_data = df[df["Class"] == "Genuine"]
        impostor_data = df[df["Class"] == "Impostor"]

        scatter_axis.scatter(
            genuine_data["Sample_ID"],
            genuine_data["Similarity_Score"],
            color="#2463a5",
            marker="o",
            alpha=0.75,
            label="Genuine",
        )
        scatter_axis.scatter(
            impostor_data["Sample_ID"],
            impostor_data["Similarity_Score"],
            color="#dc6b4b",
            marker="x",
            alpha=0.75,
            label="Impostor",
        )
        scatter_axis.axhline(
            st.session_state.threshold,
            color="#222222",
            linestyle="--",
            linewidth=2,
            label=f"Threshold = {st.session_state.threshold:.2f}",
        )
        scatter_axis.set_title("Genuine vs Impostor Similarity Scores")
        scatter_axis.set_xlabel("Attempt Number")
        scatter_axis.set_ylabel("Similarity Score")
        scatter_axis.set_ylim(0, 1)
        scatter_axis.grid(alpha=0.25)
        scatter_axis.legend()
        st.pyplot(scatter_figure, use_container_width=True)

        st.caption(
            "Interpretation: The scatter plot shows the similarity score of each "
            "authentication attempt. Genuine attempts are expected to have higher "
            "similarity scores, while impostor attempts generally have lower scores. "
            "The horizontal threshold line separates accepted scores from rejected scores."
        )
