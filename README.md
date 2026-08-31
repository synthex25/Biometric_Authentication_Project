# BioSecure

BioSecure is an academic Streamlit prototype for probabilistic modelling of fingerprint verification systems using a simulated fingerprint similarity-score dataset.

## Features

- One session-persistent simulated fingerprint dataset shared by every module
- Prior, conditional, and Bayesian posterior probability analysis
- Distribution, CDF, Gaussian-fit, effect-size, overlap, ROC/AUC, EER, and threshold analysis
- Authentication decision demonstration and statistical validation

## Structure

`app.py` handles setup and navigation. `config/` stores constants, `data/` generates the shared data, `modules/` supplies the seven pages, and `utils/` centralises calculations and figures.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Concepts

Probability, Bayes' theorem, Gaussian fitting, empirical CDFs, FAR, FRR, TAR, TRR, Cohen's d, confidence intervals, and Welch's two-sample t-test are demonstrated.

## Limitations

Scores are synthetic and the prototype is educational; results do not establish production biometric security. Future work should assess real benchmark data, calibration, ROC/DET curves, and spoofing resistance.

Team 4 · Micro Project 04 · Academic Year 2025–2026
