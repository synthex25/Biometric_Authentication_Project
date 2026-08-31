"""Reusable probability, classification, and inference calculations."""
import numpy as np
from scipy import stats


def split_scores(df):
    return (df.loc[df["Class"] == "Genuine", "Similarity_Score"].to_numpy(float), df.loc[df["Class"] == "Impostor", "Similarity_Score"].to_numpy(float))


def probability_analysis(df, threshold):
    genuine, impostor = split_scores(df); total = len(genuine) + len(impostor)
    pg, pi = len(genuine) / total if total else 0, len(impostor) / total if total else 0
    eg, ei = (genuine >= threshold).mean() if len(genuine) else 0, (impostor >= threshold).mean() if len(impostor) else 0
    denominator = eg * pg + ei * pi
    return {"total": total, "genuine_count": len(genuine), "impostor_count": len(impostor), "prior_genuine": pg, "prior_impostor": pi, "p_e_given_genuine": eg, "p_e_given_impostor": ei, "genuine_above": int((genuine >= threshold).sum()), "impostor_above": int((impostor >= threshold).sum()), "numerator": eg * pg, "denominator": denominator, "posterior_genuine": eg * pg / denominator if denominator else 0}


def performance_metrics(df, threshold):
    genuine, impostor = split_scores(df)
    tp, fn = int((genuine >= threshold).sum()), int((genuine < threshold).sum())
    fp, tn = int((impostor >= threshold).sum()), int((impostor < threshold).sum())
    return {"TP": tp, "FN": fn, "FP": fp, "TN": tn, "TAR": tp / len(genuine) if len(genuine) else 0, "FRR": fn / len(genuine) if len(genuine) else 0, "FAR": fp / len(impostor) if len(impostor) else 0, "TRR": tn / len(impostor) if len(impostor) else 0}


def descriptive_statistics(scores):
    return {"Samples": len(scores), "Mean": np.mean(scores), "Standard Deviation": np.std(scores, ddof=1), "Median": np.median(scores), "Minimum": np.min(scores), "Maximum": np.max(scores)}


def effect_size_and_overlap(genuine, impostor):
    pooled = np.sqrt(((len(genuine)-1)*np.var(genuine, ddof=1)+(len(impostor)-1)*np.var(impostor, ddof=1))/(len(genuine)+len(impostor)-2))
    effect = (np.mean(genuine)-np.mean(impostor))/pooled if pooled else 0
    overlap = 2 * stats.norm.cdf(-abs(effect)/2)
    return {"mean_difference": np.mean(genuine)-np.mean(impostor), "pooled_sd": pooled, "effect_size": effect, "overlap": overlap, "separation": 1-overlap}


def confidence_interval(scores, confidence=.95):
    mean, sem = np.mean(scores), stats.sem(scores)
    margin = stats.t.ppf((1+confidence)/2, len(scores)-1) * sem
    return mean-margin, mean+margin


def hypothesis_test(genuine, impostor):
    return stats.ttest_ind(genuine, impostor, equal_var=False)


def threshold_sweep(df, thresholds=None):
    """Evaluate biometric operating rates over thresholds and estimate EER."""
    thresholds = np.linspace(0, 1, 101) if thresholds is None else np.asarray(thresholds)
    rows = []
    for threshold in thresholds:
        metrics = performance_metrics(df, threshold)
        rows.append({"threshold": threshold, **metrics})
    eer_index = int(np.argmin([abs(row["FAR"] - row["FRR"]) for row in rows]))
    eer = (rows[eer_index]["FAR"] + rows[eer_index]["FRR"]) / 2
    return rows, {"threshold": rows[eer_index]["threshold"], "eer": eer}


def roc_metrics(df):
    """Compute a score-based ROC curve and trapezoidal AUC without extra dependencies."""
    genuine, impostor = split_scores(df)
    thresholds = np.r_[np.inf, np.sort(np.unique(np.r_[genuine, impostor]))[::-1], -np.inf]
    fpr = np.array([(impostor >= threshold).mean() for threshold in thresholds])
    tpr = np.array([(genuine >= threshold).mean() for threshold in thresholds])
    order = np.argsort(fpr)
    return fpr[order], tpr[order], float(np.trapezoid(tpr[order], fpr[order]))


# =============================================================================
# Discrete and continuous rare-event modeling: Bernoulli, Binomial, Poisson,
# Exponential. These treat a single authentication attempt as a Bernoulli
# trial, the count of successes across attempts as Binomial, the count of
# rare false-acceptance events as Poisson (the classical rare-event
# approximation to Binomial), and the waiting time between successive
# false-acceptance events as Exponential.
# =============================================================================

def bernoulli_model(df, threshold):
    """Model a single authentication attempt as a Bernoulli trial for each class."""
    genuine, impostor = split_scores(df)
    genuine_trials, impostor_trials = len(genuine), len(impostor)
    genuine_successes = int((genuine >= threshold).sum())
    impostor_successes = int((impostor >= threshold).sum())
    p_genuine_accept = genuine_successes / genuine_trials if genuine_trials else 0
    p_impostor_accept = impostor_successes / impostor_trials if impostor_trials else 0
    return {
        "genuine_trials": genuine_trials,
        "impostor_trials": impostor_trials,
        "genuine_successes": genuine_successes,
        "impostor_successes": impostor_successes,
        "p_genuine_accept": p_genuine_accept,
        "p_impostor_accept": p_impostor_accept,
        "variance_genuine": p_genuine_accept * (1 - p_genuine_accept),
        "variance_impostor": p_impostor_accept * (1 - p_impostor_accept),
    }


def binomial_model(n_trials, p, k_values=None):
    """Return the Binomial(n, p) PMF, mean, and standard deviation."""
    n_trials = int(n_trials)
    if k_values is None:
        k_values = np.arange(0, n_trials + 1)
    else:
        k_values = np.asarray(k_values)
    pmf = stats.binom.pmf(k_values, n_trials, p)
    return {
        "n": n_trials,
        "p": p,
        "k": k_values,
        "pmf": pmf,
        "mean": n_trials * p,
        "std": float(np.sqrt(n_trials * p * (1 - p))) if 0 < p < 1 else 0.0,
    }


def poisson_model(lam, k_max=None):
    """Return the Poisson(lambda) PMF, mean, and standard deviation."""
    lam = max(float(lam), 0.0)
    if k_max is None:
        k_max = int(max(10, lam + 4 * np.sqrt(lam) if lam > 0 else 10))
    k_values = np.arange(0, k_max + 1)
    pmf = stats.poisson.pmf(k_values, lam) if lam > 0 else np.r_[1.0, np.zeros(k_max)]
    return {
        "lambda": lam,
        "k": k_values,
        "pmf": pmf,
        "mean": lam,
        "std": float(np.sqrt(lam)),
    }


def binomial_poisson_comparison(n_trials, p):
    """Compare the exact Binomial(n, p) with its Poisson(lambda = n*p) approximation.

    This is the standard rare-event approximation: valid when n is large and
    p is small, which is exactly the false-acceptance-rate scenario in
    biometric authentication.
    """
    lam = n_trials * p
    binomial = binomial_model(n_trials, p)
    poisson = poisson_model(lam, k_max=int(binomial["k"][-1]) if len(binomial["k"]) else 10)
    max_absolute_difference = float(np.max(np.abs(binomial["pmf"][: len(poisson["pmf"])] - poisson["pmf"][: len(binomial["pmf"])])))
    return {"binomial": binomial, "poisson": poisson, "lambda": lam, "max_absolute_difference": max_absolute_difference}


def projected_breach_distribution(far, future_attempts):
    """Poisson-project the expected number of false-acceptance breaches over a future batch of attempts."""
    lam = far * future_attempts
    return poisson_model(lam)


def false_accept_gaps(df, threshold):
    """Return attempt-count gaps between successive impostor false-acceptance events.

    Attempts are ordered by Sample_ID to approximate a sequential attempt
    stream. A false-acceptance event occurs when an Impostor attempt scores
    at or above the threshold. The gap is the number of attempts between one
    such event and the next.
    """
    ordered = df.sort_values("Sample_ID")
    is_breach = (ordered["Class"] == "Impostor") & (ordered["Similarity_Score"] >= threshold)
    breach_sample_ids = ordered.loc[is_breach, "Sample_ID"].to_numpy(dtype=float)
    if len(breach_sample_ids) < 2:
        return np.array([])
    return np.diff(breach_sample_ids)


def exponential_model(gaps):
    """Fit an Exponential distribution to observed inter-breach attempt gaps."""
    if len(gaps) == 0:
        return None
    mean_gap = float(np.mean(gaps))
    rate = 1.0 / mean_gap if mean_gap > 0 else 0.0
    x = np.linspace(0, float(gaps.max()) * 1.2 if gaps.max() > 0 else 1.0, 300)
    pdf = stats.expon.pdf(x, scale=1 / rate) if rate > 0 else np.zeros_like(x)
    return {
        "rate": rate,
        "mean_gap": mean_gap,
        "gaps": gaps,
        "x": x,
        "pdf": pdf,
        "prob_no_breach_within": lambda n_attempts: float(np.exp(-rate * n_attempts)) if rate > 0 else 1.0,
    }
