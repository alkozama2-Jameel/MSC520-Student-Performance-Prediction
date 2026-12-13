# Methodology (summary)

The full rationale is in the technical report (`report/`); this page is the quick reference.

## Problem and research questions

Binary classification: predict whether a secondary-school student will **fail** a subject (final grade G3 < 10 on the 0–20 Portuguese scale). Positive class = Fail, because missing an at-risk student (false negative) is the costlier error for an early-warning, decision-support tool.

- **RQ1** How effectively can Random Forest (RF) and a multilayer perceptron (MLP) predict failure on real school data, relative to meaningful baselines?
- **RQ2** Which of the two performs better, generalises better and costs less under one consistent protocol, and is the difference larger than sampling uncertainty?
- **RQ3** Which variables drive the predictions, and do the two models agree?
- **RQ4** What fairness, privacy, ethical and validity limits apply?

## Success criteria (fixed before running experiments)

1. Each principal model's test F1 (Fail) exceeds the stratified Dummy and its 95 % bootstrap CI lower bound is above the Dummy's point estimate.
2. A claim that one model is better requires the paired-bootstrap 95 % CI of the difference to exclude 0 **and** consistency across the 10-seed repeated-split study.
3. Machine-learning models are only called useful in Scenario B if they beat the one-rule teacher heuristic (G2 < 10).
4. Every number in the report is traceable to a file in `results/`.

## Scenarios

| Scenario | Features | Prediction time | Purpose |
|---|---|---|---|
| A – early | 30 demographic, social and school attributes (no grades) | Start of the year | Early intervention |
| B – later-stage | A + G1 + G2 | After the 2nd grading period | Upper bound; shows the dominance of prior grades |

G3 is excluded everywhere (it defines the target). G1/G2 are legitimate only in B because they exist before G3 is awarded.

## Protocol (identical for all models, datasets and scenarios)

1. Validate file hash, schema and value ranges.
2. Stratified 80/20 split (seed 42); test set untouched until model selection ends.
3. Preprocessing inside a scikit-learn `Pipeline` (one-hot for nominal, standardisation for LR/MLP), refitted in every CV fold.
4. `RandomizedSearchCV`, 5-fold stratified CV on the training split, scoring = F1 (Fail); budgets LR 20, RF 40, MLP 40; `class_weight ∈ {None, balanced}` tuned for every learner (MLP via a sample-weight wrapper).
5. Refit the selected configuration on the full training split; predict the test set once (threshold 0.5).
6. Metrics with 2,000× bootstrap 95 % CIs; paired bootstrap for model differences.
7. Permutation importance (30 repeats, PR-AUC) for RF and MLP on the test set.
8. Subgroup error rates (sex, address, school) with Wilson CIs.
9. Repeated-split study: 10 new seeds, complete re-tuning (10 candidates/model), Portuguese data.

## Baselines

| Baseline | Why |
|---|---|
| Dummy, majority class | Shows the accuracy trap (84.6 % accuracy, 0 recall) |
| Dummy, stratified | Chance level for F1 |
| Rule baseline | What a teacher could do with no model: A → "has ≥ 1 past failure", B → "G2 < 10" (cf. the naive predictor of Cortez & Silva, 2008) |
| Logistic regression | Simple, interpretable learned model: tests whether non-linear models add value |
