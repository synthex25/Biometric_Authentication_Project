"""Interactive threshold-based authentication demonstration."""

import matplotlib.pyplot as plt
import streamlit as st

from utils.calculations import performance_metrics, split_scores
from utils.visualizations import confusion_matrix


def _authentication_score_chart(dataset, threshold):
    """Plot the existing genuine and impostor scores against their attempt numbers."""
    genuine_data = dataset[dataset["Class"] == "Genuine"]
    impostor_data = dataset[dataset["Class"] == "Impostor"]

    figure, axis = plt.subplots(figsize=(10, 5))
    axis.scatter(
        genuine_data["Sample_ID"],
        genuine_data["Similarity_Score"],
        color="#2463a5",
        marker="o",
        alpha=0.7,
        label="Genuine",
    )
    axis.scatter(
        impostor_data["Sample_ID"],
        impostor_data["Similarity_Score"],
        color="#dc6b4b",
        marker="x",
        alpha=0.7,
        label="Impostor",
    )
    axis.axhline(
        threshold,
        color="#222222",
        linestyle="--",
        linewidth=2,
        label=f"Threshold = {threshold:.2f}",
    )
    axis.set_title("Genuine and Impostor Authentication Scores")
    axis.set_xlabel("Attempt Number")
    axis.set_ylabel("Similarity Score")
    axis.set_ylim(0, 1)
    axis.grid(alpha=0.25)
    axis.legend()
    figure.tight_layout()
    return figure


def render_authentication():
    """Render the interactive demonstration and dataset-based authentication results."""
    st.markdown('<div class="section-title">Fingerprint Authentication</div>', unsafe_allow_html=True)

    if st.session_state.dataset is None:
        st.warning("Please generate the biometric dataset in Step 2 first.")
        return

    dataset = st.session_state.dataset

    # Keep the existing interactive authentication demonstration.
    users = sorted(dataset["User_ID"].unique())
    reference = st.selectbox("Reference user / User ID", users)
    score = st.slider("Query fingerprint similarity score", 0.0, 1.0, 0.75, 0.01)
    threshold = st.session_state.threshold
    accepted = score >= threshold

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Reference fingerprint", reference)
    c2.metric("Similarity score", f"{score:.2f}")
    c3.metric("Authentication threshold", f"{threshold:.2f}")
    c4.metric("Difference from threshold", f"{score - threshold:+.2f}")

    if accepted:
        st.success("AUTHENTICATION ACCEPTED - Classification: Genuine")
    else:
        st.error("AUTHENTICATION REJECTED - Classification: Impostor")

    st.caption(
        "Similarity-score-based fingerprint authentication prototype. The score represents "
        "the similarity between the query fingerprint and the claimed/reference fingerprint; "
        "no fingerprint image extraction pipeline is implemented."
    )
    st.subheader("Conceptual fingerprint-verification workflow")
    st.write(
        "Reference fingerprint -> preprocessing -> feature extraction -> query-template "
        "comparison -> similarity score -> threshold decision -> Genuine / Impostor"
    )

    # Calculate all dataset authentication outcomes at the current shared threshold.
    genuine_scores, impostor_scores = split_scores(dataset)
    metrics = performance_metrics(dataset, threshold)
    total_attempts = len(dataset)
    accuracy = (metrics["TP"] + metrics["TN"]) / total_attempts if total_attempts else 0

    st.subheader("Dataset Authentication Performance")
    count_columns = st.columns(4)
    count_columns[0].metric("True Positives (TP)", metrics["TP"])
    count_columns[1].metric("True Negatives (TN)", metrics["TN"])
    count_columns[2].metric("False Positives (FP)", metrics["FP"])
    count_columns[3].metric("False Negatives (FN)", metrics["FN"])

    rate_columns = st.columns(5)
    rate_columns[0].metric("TAR", f"{metrics['TAR']:.2%}")
    rate_columns[1].metric("FRR", f"{metrics['FRR']:.2%}")
    rate_columns[2].metric("TRR", f"{metrics['TRR']:.2%}")
    rate_columns[3].metric("FAR", f"{metrics['FAR']:.2%}")
    rate_columns[4].metric("Accuracy", f"{accuracy:.2%}")

    st.caption(
        f"TAR = {metrics['TP']} / {len(genuine_scores)}, FRR = {metrics['FN']} / {len(genuine_scores)}, "
        f"TRR = {metrics['TN']} / {len(impostor_scores)}, FAR = {metrics['FP']} / {len(impostor_scores)}."
    )

    st.subheader("Confusion Matrix")
    st.pyplot(confusion_matrix(metrics), use_container_width=False)

    st.subheader("Authentication Score Scatter Plot")
    st.pyplot(_authentication_score_chart(dataset, threshold), use_container_width=True)

    st.subheader("Dataset Authentication Results")
    result_table = dataset[["Sample_ID", "User_ID", "Attempt_ID", "Class", "Similarity_Score"]].copy()
    result_table["System Decision"] = result_table["Similarity_Score"].ge(threshold).map(
        {True: "Accepted", False: "Rejected"}
    )
    result_table["Authentication Result"] = [
        "True Positive" if actual_class == "Genuine" and decision == "Accepted"
        else "False Negative" if actual_class == "Genuine"
        else "False Positive" if decision == "Accepted"
        else "True Negative"
        for actual_class, decision in zip(result_table["Class"], result_table["System Decision"])
    ]
    st.dataframe(result_table.head(25), use_container_width=True, hide_index=True)
    st.caption("Showing the first 25 dataset attempts. Every result is classified using the current threshold.")

    st.subheader("Automatic Interpretation")
    st.info(
        f"At the current threshold of {threshold:.2f}, the observed dataset accepts "
        f"{metrics['TAR']:.2%} of genuine attempts and incorrectly accepts "
        f"{metrics['FAR']:.2%} of impostor attempts. It correctly rejects "
        f"{metrics['TRR']:.2%} of impostor attempts, with an overall accuracy of "
        f"{accuracy:.2%}. Changing the threshold updates these values immediately."
    )
"""Interactive threshold-based authentication demonstration."""

import matplotlib.pyplot as plt
import streamlit as st

from utils.calculations import performance_metrics, split_scores
from utils.visualizations import confusion_matrix


def _authentication_score_chart(dataset, threshold):
    """Plot genuine and impostor scores against their attempt numbers."""
    genuine_data = dataset[dataset["Class"] == "Genuine"]
    impostor_data = dataset[dataset["Class"] == "Impostor"]

    figure, axis = plt.subplots(figsize=(10, 5))

    axis.scatter(
        genuine_data["Sample_ID"],
        genuine_data["Similarity_Score"],
        color="#2463a5",
        marker="o",
        alpha=0.7,
        label="Genuine",
    )

    axis.scatter(
        impostor_data["Sample_ID"],
        impostor_data["Similarity_Score"],
        color="#dc6b4b",
        marker="x",
        alpha=0.7,
        label="Impostor",
    )

    axis.axhline(
        threshold,
        color="#222222",
        linestyle="--",
        linewidth=2,
        label=f"Threshold = {threshold:.2f}",
    )

    axis.set_title("Genuine and Impostor Authentication Scores")
    axis.set_xlabel("Attempt Number")
    axis.set_ylabel("Similarity Score")
    axis.set_ylim(0, 1)
    axis.grid(alpha=0.25)
    axis.legend()

    figure.tight_layout()

    return figure


def render_authentication():
    """Render the interactive authentication demonstration."""

    st.markdown(
        '<div class="section-title">Fingerprint Authentication</div>',
        unsafe_allow_html=True,
    )

    # Check whether Step 2 dataset exists
    if st.session_state.dataset is None:
        st.warning("Please generate the biometric dataset in Step 2 first.")
        return

    dataset = st.session_state.dataset

    # ==========================================================
    # 1. INTERACTIVE AUTHENTICATION
    # ==========================================================

    users = sorted(dataset["User_ID"].unique())

    reference = st.selectbox(
        "Reference user / User ID",
        users,
    )

    score = st.slider(
        "Query fingerprint similarity score",
        0.0,
        1.0,
        0.75,
        0.01,
    )

    # Use the shared threshold from the project
    threshold = st.session_state.threshold

    accepted = score >= threshold

    # ==========================================================
    # AUTHENTICATION INFORMATION
    # ==========================================================

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Reference fingerprint",
        reference,
    )

    c2.metric(
        "Similarity score",
        f"{score:.2f}",
    )

    c3.metric(
        "Authentication threshold",
        f"{threshold:.2f}",
    )

    c4.metric(
        "Difference from threshold",
        f"{score - threshold:+.2f}",
    )

    # ==========================================================
    # AUTHENTICATION DECISION
    # ==========================================================

    if accepted:
        st.success("AUTHENTICATION ACCEPTED - Classification: Genuine")
    else:
        st.error("AUTHENTICATION REJECTED - Classification: Impostor")

    st.caption(
        "Similarity-score-based fingerprint authentication prototype. "
        "The score represents the similarity between the query fingerprint "
        "and the claimed/reference fingerprint; no fingerprint image "
        "extraction pipeline is implemented."
    )

    # ==========================================================
    # 2. CONCEPTUAL WORKFLOW
    # ==========================================================

    st.subheader("Conceptual fingerprint-verification workflow")

    st.write(
        "Reference fingerprint → preprocessing → feature extraction → "
        "query-template comparison → similarity score → threshold decision "
        "→ Genuine / Impostor"
    )

    # ==========================================================
    # 3. DATASET AUTHENTICATION PERFORMANCE
    # ==========================================================

    genuine_scores, impostor_scores = split_scores(dataset)

    metrics = performance_metrics(
        dataset,
        threshold,
    )

    total_attempts = len(dataset)

    accuracy = (metrics["TP"] + metrics["TN"]) / total_attempts if total_attempts else 0

    st.subheader("Dataset Authentication Performance")

    # ----------------------------------------------------------
    # Confusion matrix counts
    # ----------------------------------------------------------

    count_columns = st.columns(4)

    count_columns[0].metric(
        "True Positives (TP)",
        metrics["TP"],
    )

    count_columns[1].metric(
        "True Negatives (TN)",
        metrics["TN"],
    )

    count_columns[2].metric(
        "False Positives (FP)",
        metrics["FP"],
    )

    count_columns[3].metric(
        "False Negatives (FN)",
        metrics["FN"],
    )

    # ----------------------------------------------------------
    # Performance rates
    # ----------------------------------------------------------

    rate_columns = st.columns(5)

    rate_columns[0].metric(
        "TAR",
        f"{metrics['TAR']:.2%}",
    )

    rate_columns[1].metric(
        "FRR",
        f"{metrics['FRR']:.2%}",
    )

    rate_columns[2].metric(
        "TRR",
        f"{metrics['TRR']:.2%}",
    )

    rate_columns[3].metric(
        "FAR",
        f"{metrics['FAR']:.2%}",
    )

    rate_columns[4].metric(
        "Accuracy",
        f"{accuracy:.2%}",
    )

    st.caption(
        f"TAR = {metrics['TP']} / {len(genuine_scores)}, "
        f"FRR = {metrics['FN']} / {len(genuine_scores)}, "
        f"TRR = {metrics['TN']} / {len(impostor_scores)}, "
        f"FAR = {metrics['FP']} / {len(impostor_scores)}."
    )

    # ==========================================================
    # 4. CONFUSION MATRIX
    # ==========================================================

    st.subheader("Confusion Matrix")

    st.pyplot(
        confusion_matrix(metrics),
        use_container_width=False,
    )

    # ==========================================================
    # 5. AUTHENTICATION SCORE SCATTER PLOT
    # ==========================================================

    st.subheader("Authentication Score Scatter Plot")

    st.pyplot(
        _authentication_score_chart(
            dataset,
            threshold,
        ),
        use_container_width=True,
    )

    # ==========================================================
    # 6. DATASET AUTHENTICATION RESULTS
    # ==========================================================

    st.subheader("Dataset Authentication Results")

    result_table = dataset[
        [
            "Sample_ID",
            "User_ID",
            "Attempt_ID",
            "Class",
            "Similarity_Score",
        ]
    ].copy()

    result_table["System Decision"] = (
        result_table["Similarity_Score"]
        .ge(threshold)
        .map(
            {
                True: "Accepted",
                False: "Rejected",
            }
        )
    )

    result_table["Authentication Result"] = [
        (
            "True Positive"
            if actual_class == "Genuine" and decision == "Accepted"
            else (
                "False Negative"
                if actual_class == "Genuine"
                else "False Positive" if decision == "Accepted" else "True Negative"
            )
        )
        for actual_class, decision in zip(
            result_table["Class"],
            result_table["System Decision"],
        )
    ]

    st.dataframe(
        result_table.head(25),
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Showing the first 25 dataset attempts. "
        "Every result is classified using the current threshold."
    )

    # ==========================================================
    # 7. AUTOMATIC INTERPRETATION
    # ==========================================================

    st.subheader("Automatic Interpretation")

    st.info(
        f"At the current threshold of {threshold:.2f}, "
        f"the observed dataset accepts {metrics['TAR']:.2%} "
        f"of genuine attempts and incorrectly accepts "
        f"{metrics['FAR']:.2%} of impostor attempts. "
        f"It correctly rejects {metrics['TRR']:.2%} of impostor "
        f"attempts, with an overall accuracy of {accuracy:.2%}. "
        f"Changing the threshold updates these values immediately."
    )

    # ==========================================================
    # 8. CONNECTION WITH PREVIOUS ANALYSIS
    # ==========================================================

    st.subheader("Connection with Previous Analysis")

    st.write(
        "The authentication threshold is selected based on the "
        "similarity-score distributions analyzed in Step 4. "
        "Genuine scores above the threshold are accepted, while "
        "impostor scores below the threshold are rejected. "
        "The resulting TP, TN, FP and FN values are used to "
        "evaluate authentication performance."
    )
