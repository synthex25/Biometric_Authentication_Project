"""Step 3: probability and Bayesian analysis for biometric authentication."""

import matplotlib.pyplot as plt
import streamlit as st


from config.settings import MAX_THRESHOLD, MIN_THRESHOLD, THRESHOLD_STEP
from utils.calculations import probability_analysis
from utils.visualizations import class_probability_chart


def _prior_posterior_chart(prior_genuine, posterior_genuine, prior_impostor, posterior_impostor):
    """Create the four-probability comparison requested for Step 3."""
    labels = ["Prior\nGenuine", "Posterior\nGenuine", "Prior\nImpostor", "Posterior\nImpostor"]
    values = [prior_genuine, posterior_genuine, prior_impostor, posterior_impostor]
    colors = ["#91b9df", "#2463a5", "#f1ae9b", "#dc6b4b"]

    figure, axis = plt.subplots(figsize=(9, 4.5))
    bars = axis.bar(labels, values, color=colors)
    axis.set_ylim(0, 1)
    axis.set_ylabel("Probability")
    axis.set_title("Prior and Posterior Probability Comparison")
    axis.grid(axis="y", alpha=0.2)
    for bar, value in zip(bars, values):
        axis.text(bar.get_x() + bar.get_width() / 2, min(value + 0.03, 0.97), f"{value:.4f}", ha="center")
    return figure


def render_probability_analysis():
    """Render the probability analysis page using the current biometric dataset."""
    st.markdown('<div class="section-title">Probability Analysis — Step 3</div>', unsafe_allow_html=True)

    if st.session_state.dataset is None:
        st.warning("Please generate the biometric dataset in Step 2 first.")
        return

    # The slider updates the same threshold used by the other project pages.
    threshold = st.slider(
        "Authentication similarity threshold",
        MIN_THRESHOLD,
        MAX_THRESHOLD,
        float(st.session_state.threshold),
        THRESHOLD_STEP,
    )
    st.session_state.threshold = threshold
    st.caption(f"Current threshold: {threshold:.2f}")

    # Get all count and probability values from the shared calculation function.
    results = probability_analysis(st.session_state.dataset, threshold)
    total = results["total"]
    genuine_count = results["genuine_count"]
    impostor_count = results["impostor_count"]
    prior_genuine = results["prior_genuine"]
    prior_impostor = results["prior_impostor"]
    p_e_given_genuine = results["p_e_given_genuine"]
    p_e_given_impostor = results["p_e_given_impostor"]
    genuine_above = results["genuine_above"]
    impostor_above = results["impostor_above"]
    numerator = results["numerator"]
    denominator = results["denominator"]

    # When no score passes the threshold, Bayes' theorem cannot update the priors.
    if denominator > 0:
        posterior_genuine = results["posterior_genuine"]
        posterior_impostor = 1 - posterior_genuine
    else:
        posterior_genuine = prior_genuine
        posterior_impostor = prior_impostor

    st.subheader("1. Dataset Summary")
    summary_columns = st.columns(5)
    summary_columns[0].metric("Total attempts", total)
    summary_columns[1].metric("Genuine attempts", genuine_count)
    summary_columns[2].metric("Impostor attempts", impostor_count)
    summary_columns[3].metric("Genuine percentage", f"{prior_genuine:.2%}")
    summary_columns[4].metric("Impostor percentage", f"{prior_impostor:.2%}")

    st.subheader("2. Probability Axioms")
    st.markdown(
        "- `P(A) ≥ 0`: every probability is zero or positive.\n"
        "- `P(S) = 1`: the complete sample space has probability one.\n"
        "- Genuine and Impostor are mutually exclusive, so `P(Genuine) + P(Impostor) = 1`."
    )
    st.write("The sample space contains all authentication attempts, each labelled Genuine or Impostor.")

    st.subheader("3. Prior Probability")
    st.write("Prior probabilities describe an attempt before looking at its similarity score.")
    st.code(
        f"P(Genuine) = Genuine attempts / Total attempts\n"
        f"P(Genuine) = {genuine_count} / {total} = {prior_genuine:.4f}\n\n"
        f"P(Impostor) = Impostor attempts / Total attempts\n"
        f"P(Impostor) = {impostor_count} / {total} = {prior_impostor:.4f}"
    )
    st.pyplot(class_probability_chart(prior_genuine, prior_impostor, "Prior Probability by Actual Class"), use_container_width=True)

    st.subheader("4. Evidence and Conditional Probability")
    st.write(f"Evidence `E` means: similarity score ≥ selected threshold ({threshold:.2f}).")
    evidence_columns = st.columns(2)
    evidence_columns[0].metric("Genuine scores at or above threshold", genuine_above)
    evidence_columns[1].metric("Impostor scores at or above threshold", impostor_above)
    st.code(
        f"P(E | Genuine) = Genuine scores ≥ {threshold:.2f} / Total Genuine scores\n"
        f"P(E | Genuine) = {genuine_above} / {genuine_count} = {p_e_given_genuine:.4f}\n\n"
        f"P(E | Impostor) = Impostor scores ≥ {threshold:.2f} / Total Impostor scores\n"
        f"P(E | Impostor) = {impostor_above} / {impostor_count} = {p_e_given_impostor:.4f}"
    )
    st.pyplot(
        class_probability_chart(p_e_given_genuine, p_e_given_impostor, f"Probability of Score ≥ {threshold:.2f} by Actual Class"),
        use_container_width=True,
    )

    st.subheader("5. Law of Total Probability")
    st.latex(r"P(E) = P(E \mid G)P(G) + P(E \mid I)P(I)")
    impostor_component = p_e_given_impostor * prior_impostor
    st.code(
        f"P(E) = ({p_e_given_genuine:.4f} × {prior_genuine:.4f}) + ({p_e_given_impostor:.4f} × {prior_impostor:.4f})\n"
        f"P(E) = {numerator:.6f} + {impostor_component:.6f}\n"
        f"P(E) = {denominator:.6f}"
    )

    st.subheader("6. Bayes' Theorem")
    st.latex(r"P(G \mid E) = \frac{P(E \mid G)P(G)}{P(E \mid G)P(G) + P(E \mid I)P(I)}")
    st.code(
        f"Numerator = P(E | G) × P(G)\n"
        f"Numerator = {p_e_given_genuine:.4f} × {prior_genuine:.4f} = {numerator:.6f}\n\n"
        f"Denominator = P(E | G)P(G) + P(E | I)P(I)\n"
        f"Denominator = {denominator:.6f}\n\n"
        f"Posterior = Numerator / Denominator\n"
        f"P(Genuine | Evidence) = {posterior_genuine:.4f}"
    )
    if denominator == 0:
        st.info("No score passes this threshold, so P(E) is zero. The displayed posterior values equal the priors.")
    posterior_columns = st.columns(2)
    posterior_columns[0].metric("P(Genuine | Evidence)", f"{posterior_genuine:.4f}")
    posterior_columns[1].metric("P(Impostor | Evidence)", f"{posterior_impostor:.4f}")
    st.caption(f"Posterior total: {posterior_genuine + posterior_impostor:.4f}")

    st.subheader("7. Likelihood Ratio")
    if p_e_given_impostor == 0:
        likelihood_ratio_text = "∞"
        likelihood_calculation = f"{p_e_given_genuine:.4f} / 0 = ∞"
    else:
        likelihood_ratio = p_e_given_genuine / p_e_given_impostor
        likelihood_ratio_text = f"{likelihood_ratio:.4f}"
        likelihood_calculation = f"{p_e_given_genuine:.4f} / {p_e_given_impostor:.4f} = {likelihood_ratio:.4f}"
    st.code("Likelihood Ratio = P(E | Genuine) / P(E | Impostor)\n" f"Likelihood Ratio = {likelihood_calculation}")
    st.metric("Likelihood Ratio", likelihood_ratio_text)
    st.write("A higher likelihood ratio means the evidence supports a genuine authentication more strongly than an impostor authentication.")

    st.subheader("8. Prior vs Posterior Visualization")
    st.pyplot(
        _prior_posterior_chart(prior_genuine, posterior_genuine, prior_impostor, posterior_impostor),
        use_container_width=True,
    )

    st.subheader("9. Final Interpretation")
    if denominator == 0:
        st.write(f"At the selected threshold of {threshold:.2f}, no authentication score passes the threshold, so there is no evidence to update the prior probability.")
    else:
        st.write(
            f"At the selected threshold of {threshold:.2f}, the probability that an authentication attempt is genuine, "
            f"given that its score passes the threshold, is {posterior_genuine:.2%}."
        )
