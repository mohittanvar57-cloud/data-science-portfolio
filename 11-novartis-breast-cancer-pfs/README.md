# Novartis — Breast Cancer Progression Prediction (PFS)

End-to-end **Survival Analysis** pipeline predicting **Progression-Free Survival (PFS)** in advanced breast cancer patients using only baseline medical history and the **first 99 days of treatment** (including the first follow-up visit).

Built for the [Novartis — Breast Cancer Progression Prediction](https://www.kaggle.com/competitions/novartis-breastcancer/) Kaggle competition.

> **Data Compliance Notice:** Per **Section B(5)** of the official competition rules, raw competition datasets (`train.csv`, `test.csv`, and longitudinal tables) are **Competition Use Only** and are strictly excluded from this public repository. Only pipeline code, methodology, evaluation metrics, and aggregated portfolio visuals are shared here.

---

## 1. Problem Overview

When breast cancer spreads, care teams often wait months to determine whether a therapy is working. This challenge asks participants to rank patients by their relative risk of disease progression (`PROGRESS`, `PROGRESSDAY > 99`) using early clinical records up to Day 99.

- **Task:** Right-censored Time-to-Event / Survival Prediction (Day-99 landmark risk set)
- **Training Cohort:** 1,146 observational registry patients (`STUDYTYPE = 2`), ~52.9% progression event rate (`PROGRESS = 1`), outcomes ranging from Day 100 to Day 2,515
- **Hidden Test Cohort:** ~920 patients spanning both observational (`STUDYTYPE = 2`) and interventional clinical trial (`STUDYTYPE = 1`) settings
- **Evaluation Metric:** **Domain-Stratified Harrell's Concordance Index (C-index)** — computed identically to `lifelines.utils.concordance_index(PROGRESSDAY, -prediction, PROGRESS)` separately inside each `STUDYTYPE` stratum, then averaged equally. Higher values indicate better risk ranking (up to `1.0`).

---

## 2. Iterative Progression

Every modeling and feature-engineering upgrade improved both **local 5-fold Stratified CV (OOF C-index)** and the **hidden Public Leaderboard (35% of test cohort)** in lockstep:

| Version | Model & Strategy | Features | Local OOF C-index (`STUDYTYPE=2`) | Public LB Score | Key Takeaway |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **V2 (Baseline)** | LightGBM Regression (`-log1p(PROGRESSDAY)`) | 338 | `0.56999` | **`0.67`** | Strong initial transfer to `STUDYTYPE=1`, but ignores right-censoring |
| **V3** | **XGBoost `survival:cox`** (1-seed) | 338 | `0.60239` | **`0.68`** | Native survival loss (`+0.0324` OOF / `+0.01` LB) |
| **V4 (Best)** | **XGBoost `survival:cox`** (3-seed) + `PriorMED` & Slopes | **358** | **`0.61566`** | **`0.70`** | Multi-seed averaging + clinical trajectory signals (`+0.0133` OOF / `+0.02` LB) |

*Note: A blended `XGBoost Cox + AFT` model (`0.61285` OOF) and single-seed AFT (`0.60769` OOF) were also evaluated in V4, with pure 3-seed `XGBoost survival:cox` achieving the strongest validation ranking.*

---

## 3. Methodology

### A. Domain-Shift-Safe Preprocessing
Because training contains only `STUDYTYPE = 2` while the hidden test set mixes `STUDYTYPE = 1` and `STUDYTYPE = 2`:
- Dropped `STUDYTYPE` and constant/all-zero alias columns in `train.csv` (e.g., `THERAPY5` and study-specific aliases).
- Excluded `QRSINTERV` and `PRINTERV` from `ECG.csv` (always missing in `STUDYTYPE = 1`).
- Implemented a pure-NumPy Harrell's C-index evaluator so the entire pipeline runs **100% offline** in Kaggle Code Competition rerun environments.

### B. Feature Engineering (`358` Features)
- **Longitudinal Aggregations (Day ≤ 99):** Computed `count`, `min`, `max`, `mean`, `first`, `last`, and raw `delta` (`last - first`) across `VS`, `ECOG`, `ECG`, `QS1` (EORTC QLQ-C30), and `QS2` (EORTC QLQ-BR23).
- **Rate-of-Change Slopes:** Per-day linear slopes for `ECOG`, quality-of-life scores (`SCORE1–5`), heart rate, weight, and systolic blood pressure to capture early trajectory rather than static snapshots.
- **`PriorMED` Response Signals:** Extracted prior progression-induced discontinuation (`PTMEDREAS == 1`), prior progressive disease (`PTMEDBRESP == 4`), prior CR/PR response history, unique drug counts, regimen counts, and treatment duration/recency.
- **Safety Ratios & Missingness:** Computed serious adverse event ratio (`SAECOUNT / (SAECOUNT + CTCCOUNT + 1)`), concomitant-medication burden (`CMCOUNT / (MHCOUNT + 1)`), and per-patient missingness count.

### C. Modeling & Validation
- **Objective:** `XGBoost` with `survival:cox` (signed survival labels: `+PROGRESSDAY` for progressed, `-PROGRESSDAY` for right-censored) and `eval_metric="cox-nloglik"`.
- **Regularization for Small Tabular Data:** Shallow trees (`max_depth=3`), strong leaf regularization (`min_child_weight=18`, `reg_alpha=1.5`, `reg_lambda=6.0`), subsampling (`0.78`), and column subsampling (`0.55`).
- **Validation & Stability:** 5-fold `StratifiedKFold` (stratified on `PROGRESS`), averaged across **3 random seeds (`42, 2026, 777`)** (15 models total) to reduce variance and improve out-of-domain generalization.

---

## 4. Clinical & Modeling Takeaways

1. **Right-Censoring Matters:** Switching from a naive regression proxy (`0.570` OOF) to a true Cox survival objective (`0.602` OOF) produced the single largest jump in validation accuracy, correctly distinguishing censored patients from early progressors.
2. **Early Dynamics Beat Static Snapshots:** Combining baseline patient history with Day 0–99 **rate-of-change slopes** and **`PriorMED` progression history** pushed performance past **`0.70` Public LB**.
3. **Generalizing Across Study Settings:** Simple, well-regularized survival trees transfer effectively from real-world observational data (`STUDYTYPE = 2`) to controlled interventional trials (`STUDYTYPE = 1`) when study-specific alias columns are pruned.

---

## 5. Portfolio Visuals

*(Generated directly from Kaggle Notebook Output — no raw patient data exposed)*

- **`top20_features.png`** — Top 20 Day 0–99 predictors ranked by XGBoost Gain
- **`km_risk_stratification.png`** — Out-of-fold Kaplan-Meier survival curves comparing High-Risk (top 50%) vs. Low-Risk (bottom 50%) cohorts

---

## Author

**Mohit Kumar**  
Portfolio: [mohittanvar57-cloud.github.io](https://mohittanvar57-cloud.github.io) · Email: `mohittanvar57@gmail.com`
