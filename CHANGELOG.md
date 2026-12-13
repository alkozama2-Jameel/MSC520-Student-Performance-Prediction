# Changelog

All notable changes to this project. Dates are real commit dates.

## [2.0.0] – unreleased (branch `development-v2`, pending student review)

### Changed – research design
- Primary dataset is now **Portuguese** (n = 649); **Mathematics** (n = 395) is a separate replication with the identical protocol. Files are never merged; 382 overlapping students are documented.
- Scenario A (early) uses **all 30 non-grade attributes**; Scenario B (later-stage) adds **G1 and G2**. G3 is never a feature (v1 used 4 hand-picked attributes and only G1).
- Positive class = Fail (G3 < 10); primary metric = F1 for the Fail class, with recall emphasised.

### Added
- Modular package `src/` (config, data loader with SHA-256 + schema/range validation, preprocessing, baselines, Random Forest, class-weighted MLP, evaluation, explainability, fairness, overlap, plots, main).
- Baselines: majority and stratified Dummy, transparent rule baseline, regularised logistic regression.
- RandomizedSearchCV (5-fold stratified CV on the training split only; 40 RF / 40 MLP / 20 LR candidates); `class_weight` tuned for all learners.
- Metrics: accuracy, precision, recall, F1 (Fail/Pass/macro/weighted), balanced accuracy, specificity, ROC-AUC, PR-AUC, confusion matrices, training/search and inference time.
- Uncertainty: 2,000× bootstrap 95 % CIs, paired bootstrap model differences, 10-seed repeated-split study with re-tuning.
- Explainability: permutation importance (model-agnostic, raw columns) for RF and MLP + RF impurity importance; Spearman agreement.
- Fairness slicing by sex, address and school with Wilson CIs; error analysis of false negatives/positives.
- 11 automated tests (`pytest`), analysis notebook, Mermaid architecture diagrams, reproducibility protocol, requirements traceability matrix, literature matrix with verified APA 7 references, oral-defence Q&A, AI disclosure, MIT LICENSE.
- New technical report (DOCX + PDF) and 10-slide presentation (PPTX + PDF).

### Moved
- All v1.0.0 files to `archive/v1.0.0/` (history and tag `v1.0.0` untouched). See `docs/v1_audit.md`.

## [1.0.0] – 2026-11-21
- Originally published in the repository `MSC520-Math-Failure-Prediction`; the commit and tag were carried over unchanged (same SHA) to `MSC520-Student-Performance-Prediction`.
- Initial Mathematics-only comparison of Random Forest and MLP on 4–5 selected attributes (commit `5d337fc`).
