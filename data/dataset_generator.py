"""Synthetic biometric similarity-score dataset generation."""
import numpy as np
import pandas as pd


def generate_biometric_dataset(number_users=20, genuine_samples_per_user=20, impostor_samples_per_user=20, seed=42, biometric_type="Fingerprint Verification"):
    """Return a simulated fingerprint-verification dataset bounded to [0, 1]."""
    rng, records, sample_id = np.random.default_rng(seed), [], 1
    for user_number in range(1, number_users + 1):
        user_id = f"U{user_number:03d}"
        for attempt, score in enumerate(np.clip(rng.normal(.82, .09, genuine_samples_per_user), .40, 1), 1):
            records.append({"Sample_ID": sample_id, "User_ID": user_id, "Attempt_ID": f"{user_id}-G{attempt:02d}", "Biometric_Type": biometric_type, "Actual_Class": "Genuine", "Class": "Genuine", "Similarity_Score": round(float(score), 4)}); sample_id += 1
        for attempt, score in enumerate(np.clip(rng.normal(.42, .13, impostor_samples_per_user), .03, .90), 1):
            records.append({"Sample_ID": sample_id, "User_ID": user_id, "Attempt_ID": f"{user_id}-I{attempt:02d}", "Biometric_Type": biometric_type, "Actual_Class": "Impostor", "Class": "Impostor", "Similarity_Score": round(float(score), 4)}); sample_id += 1
    return pd.DataFrame(records)
