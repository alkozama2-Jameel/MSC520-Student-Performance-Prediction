# Requirements Traceability Matrix and Rubric Audit

Source of requirements: *MSC_520_AI_Individual_Project_Fall_2026-2.pdf* (sections 1–8, pp. 1–2). Status legend: **PASS** = verified with evidence; **PARTIAL** = done but needs improvement/verification; **PENDING** = needs a human action; **FAIL** = missing. Audit date: 13 Dec 2026 (UTC). Estimated marks are a self-assessment, not a prediction of the instructor's grade.

## 1. Specification requirements

| ID | Official requirement (section) | Implementation / evidence | Verification | Status |
|---|---|---|---|---|
| R1 | Predict academic performance with a real dataset (§1) | UCI Student Performance, Portuguese + Mathematics; `data/README.md` | SHA-256 + schema checks in `src/data_loader.py`; tests | PASS (official-download hash check PENDING by student) |
| R2 | Implement and compare two AI algorithms (§1.1) | `src/random_forest.py`, `src/neural_network.py`; same protocol | Executed run, `results/metrics/all_test_metrics.csv` | PASS |
| R3 | Accuracy, precision, recall, F1 (§1.2) | Plus balanced accuracy, ROC-AUC, PR-AUC, specificity, confusion matrices, time | `src/evaluation.py`; tests check known values | PASS |
| R4 | Explain which is better and why; limitations; ethics (§1.3) | Report §8.3, §10–12 | Numbers generated from results files | PASS |
| R5 | Upload code, data instructions, results, report to GitHub (§1.4, §4) | Branch `development-v2` | Push requires GitHub App access | PENDING |
| R6 | Objectives and measurable success criteria (§2) | Report §2; `docs/methodology.md` (criteria fixed before running) | — | PASS |
| R7 | Justify techniques with literature and trade-offs (§2, §3) | Report §3, §5; `docs/literature_review.md` (21 verified refs) | References checked on publisher/index pages | PASS |
| R8 | Reproducible end-to-end pipeline + meaningful baseline (§2, §3) | `python -m src.main`; 4 baselines | Full run 1,387 s, log in `results/experiment_logs/` | PASS |
| R9 | RQs, motivation, assumptions, dataset, evaluation plan (§3) | Report §1–2, §7 | — | PASS |
| R10 | Model selection, tuning, computational constraints (§3) | RandomizedSearchCV budgets; timing table (report §8.5) | `cv_folds_*.csv`, Appendix B | PASS |
| R11 | Separate train/val/test; avoid leakage; document preprocessing (§3) | Pipelines + ColumnTransformer inside CV; G3 guard; `docs/architecture.md` | Tests `test_no_target_leakage`, `test_preprocessor_fitted_on_train_only` | PASS |
| R12 | Suitable metrics, error analysis, uncertainty (§3) | Bootstrap CIs, paired bootstrap, 10-seed study; `error_analysis_*.csv` | Report §8–10 | PASS |
| R13 | Reproducibility protocol: dependencies, seeds, commands, provenance, hardware (§3) | `docs/reproducibility.md`, `requirements.txt`, `environment.json` | Clean-environment re-run by student | PARTIAL (student re-run PENDING) |
| R14 | Bias, privacy, licensing, misuse, limitations (§3) | Report §11–12; fairness CSVs | — | PASS |
| R15 | Individual repo accessible to instructor by deadline (§4) | github.com/alkozama2-Jameel/MSC520-Student-Performance-Prediction, public (checked 13 Dec) | Instructor access after merge/tag | PENDING |
| R16 | README: overview, problem, setup, run, main results (§4) | `README.md` | — | PASS |
| R17 | src/ and/or notebooks/, commented (§4) | `src/` (12 modules), executed notebook | — | PASS |
| R18 | requirements.txt with versions (§4) | Pinned versions | — | PASS |
| R19 | data/README.md with source, licence, access; no sensitive data (§4) | CSVs excluded via `.gitignore` | `git status` shows no CSV | PASS |
| R20 | results/: figures, metrics, outputs (§4) | 28 figures, CSV/JSON metrics, logs | — | PASS |
| R21 | report/ PDF; slides/ PDF or PPTX (§4) | `report/Final_Technical_Report.pdf` (+docx); `slides/Final_Presentation.pptx` (+pdf) | — | PASS |
| R22 | LICENSE, .gitignore, declaration of external code/models/AI (§4) | MIT LICENSE, `.gitignore`, `AI_DISCLOSURE.md`, report App. C | — | PASS |
| R23 | Progressive commits or release tag by 15 Dec (§4) | Nov 21 commit + Dec 13 commits on `development-v2`; tag `v2.0.0` prepared | Tag/merge need student approval | PENDING |
| R24 | Report ≈10–15 pages excl. refs/appendices, required sections (§5) | 13 pages of body (pp. 2–14 of the PDF; references from p. 15) | `pdfinfo`; section list | PASS |
| R25 | 8–10 slides (§5) | 10 slides with speaker notes | `validate.py` passed | PASS |
| R26 | Possible demo / oral defence (§5) | `docs/oral_defense_qa.md`, notebook demo | Student rehearsal | PENDING |
| R27 | Individual work; cite all sources; disclose AI; understand work (§8) | `AI_DISCLOSURE.md` | Student must read and verify everything | PENDING |

## 2. Rubric mapping (100 marks)

| Criterion | Marks | Evidence | Weaknesses / remaining gaps | Self-estimate | Status |
|---|---:|---|---|---:|---|
| Problem formulation, novelty, literature grounding | 15 | Report §1–3; 4 RQs; success criteria; literature matrix; explicit, modest gap | Novelty is methodological only (stated honestly); student must read the cited papers | 12–13 | PASS |
| Technical design, method justification, implementation | 25 | Modular tested code; justified RF/MLP design, class-weighted MLP wrapper; 4 baselines; Mermaid diagrams | No nested CV; MLP family restricted to shallow nets (justified) | 21–23 | PASS |
| Experimental rigor, baseline comparison, reproducibility | 25 | Untouched test set, bootstrap + paired CIs, 10-seed re-tuned study, replication dataset, pinned hashes, single command | Small test sets; repeated study used reduced budget; official UCI hash not yet confirmed | 21–23 | PARTIAL (hash check) |
| Critical analysis, ethics, limitations | 15 | Honest finding that rule ≈ models with G2; RF vs MLP verdict with caveats; error analysis; fairness slicing; privacy/legal; context validity | Fairness analysis under-powered (stated) | 12–14 | PASS |
| Report quality, referencing, presentation | 10 | 12-page APA 7 report; 10 slides with notes; numbers generated from results | Student should edit wording into own voice | 8–9 | PASS |
| GitHub organisation, documentation, submission compliance | 10 | Structure, README, CHANGELOG, audit, docs, tests | Not yet pushed/merged/tagged | 6–9 | PENDING |
| **Total** | **100** | | | **80–91** | |

The project is **not yet submission-ready** until R5, R15, R23 (push, merge approval, tag), R1/R13 (official hash + local re-run) and R26/R27 (student review and rehearsal) are closed.
