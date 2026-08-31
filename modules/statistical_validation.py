"""Confidence intervals and hypothesis-testing page."""

import streamlit as st

from config.settings import CONFIDENCE_LEVEL, SIGNIFICANCE_LEVEL
from utils.calculations import confidence_interval, hypothesis_test, split_scores
from utils.visualizations import confidence_interval_plot


def render_statistical_validation():
    """Render the statistical validation analysis."""

    st.markdown(
        '<div class="section-title">Statistical Validation</div>',
        unsafe_allow_html=True,
    )

    # Check whether dataset is available
    if st.session_state.dataset is None:
        st.warning("Please generate the biometric dataset in Step 2 first.")
        return

    # ---------------------------------------------------------
    # 1. Split genuine and impostor similarity scores
    # ---------------------------------------------------------
    genuine, impostor = split_scores(st.session_state.dataset)

    # ---------------------------------------------------------
    # 2. Calculate confidence intervals
    # ---------------------------------------------------------
    gci = confidence_interval(genuine, CONFIDENCE_LEVEL)

    ici = confidence_interval(impostor, CONFIDENCE_LEVEL)

    # Calculate means
    genuine_mean = genuine.mean()
    impostor_mean = impostor.mean()

    # ---------------------------------------------------------
    # 3. Confidence Intervals
    # ---------------------------------------------------------
    st.subheader(
        f"{int(CONFIDENCE_LEVEL * 100)}% confidence intervals for mean similarity score"
    )

    c1, c2 = st.columns(2)

    c1.metric("Genuine mean CI", f"[{gci[0]:.4f}, {gci[1]:.4f}]")

    c2.metric("Impostor mean CI", f"[{ici[0]:.4f}, {ici[1]:.4f}]")

    # ---------------------------------------------------------
    # 4. Confidence Interval Visualization
    # ---------------------------------------------------------
    st.pyplot(
        confidence_interval_plot(genuine_mean, gci, impostor_mean, ici),
        use_container_width=True,
    )

    # ---------------------------------------------------------
    # 5. Calculation Details
    # ---------------------------------------------------------
    st.subheader("Calculation Details")

    st.write(
        "The confidence interval estimates the range in which the "
        "population mean similarity score is expected to lie."
    )

    st.code(f"""Genuine mean = {genuine_mean:.4f}
Impostor mean = {impostor_mean:.4f}

{int(CONFIDENCE_LEVEL * 100)}% Confidence Interval:

Genuine CI = [{gci[0]:.4f}, {gci[1]:.4f}]
Impostor CI = [{ici[0]:.4f}, {ici[1]:.4f}]""")

    # ---------------------------------------------------------
    # 6. Interpretation of Confidence Intervals
    # ---------------------------------------------------------
    if gci[0] > ici[1]:
        st.success(
            "The confidence intervals do not overlap. "
            "This indicates a clear separation between the "
            "genuine and impostor mean similarity scores."
        )
    else:
        st.info(
            "The confidence intervals overlap. "
            "The difference between the two mean scores should "
            "be interpreted together with the hypothesis test."
        )

    # ---------------------------------------------------------
    # 7. Welch Two-Sample t-test
    # ---------------------------------------------------------
    statistic, p_value = hypothesis_test(genuine, impostor)

    st.subheader("Welch two-sample t-test")

    st.write("H₀: genuine and impostor mean scores do not differ.")

    st.write("H₁: genuine and impostor mean scores differ.")

    c1, c2, c3 = st.columns(3)

    c1.metric("Test statistic", f"{statistic:.4f}")

    c2.metric("p-value", f"{p_value:.3e}")

    c3.metric("α", f"{SIGNIFICANCE_LEVEL:.2f}")

    # ---------------------------------------------------------
    # 8. Hypothesis Test Calculation
    # ---------------------------------------------------------
    st.subheader("Hypothesis Test Calculation")

    st.code(f"""H₀: μGenuine = μImpostor
H₁: μGenuine ≠ μImpostor

Welch t-statistic = {statistic:.4f}
p-value = {p_value:.3e}
α = {SIGNIFICANCE_LEVEL:.2f}

Decision rule:
If p-value < α → Reject H₀
If p-value ≥ α → Fail to reject H₀""")

    # ---------------------------------------------------------
    # 9. Decision
    # ---------------------------------------------------------
    if p_value < SIGNIFICANCE_LEVEL:

        st.success(
            "Decision: Reject H₀; the observed score means " "differ significantly."
        )

    else:

        st.info(
            "Decision: Fail to reject H₀; the observed data "
            "do not provide sufficient evidence of a mean difference."
        )

    # ---------------------------------------------------------
    # 10. Chi-Square Explanation
    # ---------------------------------------------------------
    st.subheader("Why Chi-Square Test Is Not Used")

    st.caption(
        "A chi-square test is not applied directly because "
        "similarity scores are continuous. It would require "
        "categorised counts and would test association between "
        "class and score category, not equality of continuous "
        "score distributions."
    )

    # ---------------------------------------------------------
    # 11. Statistical Validation Conclusion
    # ---------------------------------------------------------
    st.subheader("Statistical Validation Conclusion")

    if p_value < SIGNIFICANCE_LEVEL:

        st.write(
            f"The {int(CONFIDENCE_LEVEL * 100)}% confidence intervals "
            f"show that the genuine and impostor mean similarity "
            f"scores are clearly separated. The Welch two-sample "
            f"t-test produced a p-value of {p_value:.3e}, which is "
            f"less than the significance level α = "
            f"{SIGNIFICANCE_LEVEL:.2f}. Therefore, H₀ is rejected "
            f"and the difference between the genuine and impostor "
            f"mean scores is statistically significant on the "
            f"observed dataset."
        )

    else:

        st.write(
            f"The {int(CONFIDENCE_LEVEL * 100)}% confidence intervals "
            f"were compared for the genuine and impostor scores. "
            f"The Welch two-sample t-test produced a p-value of "
            f"{p_value:.3e}, which is not less than α = "
            f"{SIGNIFICANCE_LEVEL:.2f}. Therefore, H₀ is not "
            f"rejected based on the observed dataset."
        )
