# Student Performance Prediction with AI: Random Forest vs Neural Network

**MSC 520 – Artificial Intelligence, Fall 2026 · Fahad Bin Sultan University**
Student: Jameel Salem Hamed Albalawi · Instructor: Dr. Mohammad A. Mezher

> Repository: https://github.com/alkozama2-Jameel/MSC520-Student-Performance-Prediction · Version 2.0.0 (branch `development-v2`). Release v1.0.0 (21 Nov 2026, Mathematics-only study) is preserved in Git history and in `archive/v1.0.0/`; see [CHANGELOG.md](CHANGELOG.md) and [docs/v1_audit.md](docs/v1_audit.md).

## Overview and problem statement

Teachers usually recognise failing students once grades are already low. This project builds a reproducible, leakage-safe machine-learning pipeline that predicts whether a secondary-school student will **fail** a subject (final grade G3 < 10 on the 0–20 scale) and compares a **Random Forest** with an **artificial neural network (multilayer perceptron)** against meaningful baselines, at two prediction times:

- **Scenario A – early:** demographic, family and school attributes only (no grades).
- **Scenario B – later-stage:** adds first- and second-period grades G1, G2. G3 is never an input.

The system is an academic **decision-support prototype**, not a tool for automated decisions about students.

### Research questions
1. **RQ1** How effectively can RF and an ANN predict failure compared with baselines?
2. **RQ2** Which performs better, generalises better, is more stable and cheaper – beyond sampling noise?
3. **RQ3** Which variables drive the predictions, and do the models agree?
4. **RQ4** What fairness, privacy, ethical and validity limitations apply?

Objectives, success criteria and the full protocol: [docs/methodology.md](docs/methodology.md).

## Dataset

UCI Student Performance (Cortez, 2008; https://doi.org/10.24432/C5TG7T; CC BY 4.0). Primary: Portuguese course (649 students, 15.4 % fail). Replication: Mathematics (395 students, 32.9 % fail), analysed separately because ≈382 students appear in both files. **The CSV files are not in this repository** – download instructions, SHA-256 digests, variable dictionary and privacy notes: [data/README.md](data/README.md).

## Repository structure

```
config/experiment_config.json   single source of truth for seeds, split, CV, budgets
src/                            data_loader, preprocessing, baseline, random_forest, neural_network,
                                evaluation, explainability, fairness, overlap, plots, main
tests/                          pytest suite (11 tests)
notebooks/                      executed analysis notebook (reads results/)
results/metrics|figures|experiment_logs   all outputs of the executed run
report/                         Final_Technical_Report.pdf (+ .docx)
slides/                         Final_Presentation.pptx (+ .pdf, with speaker notes)
docs/                           methodology, architecture (Mermaid), reproducibility, literature review,
                                requirements traceability, oral-defence Q&A, submission readiness, build scripts
archive/v1.0.0/                 previous release, unchanged
```

## Setup and run

Requirements: Python 3.11+ (results produced with 3.13), any 64-bit CPU, 2 GB RAM; no GPU.

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# place student-por.csv and student-mat.csv in data/raw/ (see data/README.md)
python -m pytest -q          # 11 tests
python -m src.main           # full experiments, ~25 min on 4 cores (use --quick for a 2-min smoke test)
python docs/build/build_report.py && python docs/build/build_slides.py   # regenerate report/slides from results
```

Random seed 42 (seeds 100–109 for the repeated-split study). Details: [docs/reproducibility.md](docs/reproducibility.md).

## Method in brief

Stratified 80/20 split → randomised hyperparameter search with 5-fold stratified CV on the training split only (F1 for the Fail class; RF 40, MLP 40, logistic regression 20 candidates; `class_weight` tuned for all) → refit → single evaluation on the untouched test set → 2,000× bootstrap CIs, paired model differences, permutation importance, subgroup slicing, error analysis → repeat on 10 new splits. Sensitivity check: Scenario A without `absences` (recorded over the same school year as G3): `python -m src.sensitivity_absences` (report §8.5). Baselines: majority and stratified dummies, a one-rule teacher heuristic (A: past failure ≥ 1; B: G2 < 10) and logistic regression. Diagrams: [docs/architecture.md](docs/architecture.md).

## Main results (executed run, `results/metrics/`)

**Portuguese (primary)** – test F1 for the Fail class [95 % bootstrap CI] / ROC-AUC

| Model | Scenario A (early) F1 | A ROC-AUC | Scenario B (with G1, G2) F1 | B ROC-AUC |
|---|---|---|---|---|
| Dummy (majority) | 0.000 [0.000, 0.000] | 0.500 | 0.000 [0.000, 0.000] | 0.500 |
| Dummy (stratified) | 0.051 [0.000, 0.167] | 0.443 | 0.051 [0.000, 0.167] | 0.443 |
| Rule baseline | 0.389 [0.167, 0.579] | 0.634 | 0.735 [0.571, 0.851] | 0.900 |
| Logistic Regression | 0.431 [0.250, 0.586] | 0.754 | 0.692 [0.526, 0.816] | 0.937 |
| Random Forest | 0.417 [0.229, 0.577] | 0.795 | 0.694 [0.526, 0.821] | 0.950 |
| Neural Network (MLP) | 0.435 [0.242, 0.600] | 0.716 | 0.773 [0.615, 0.897] | 0.952 |

**Mathematics (replication)** – test F1 for the Fail class [95 % bootstrap CI] / ROC-AUC

| Model | Scenario A (early) F1 | A ROC-AUC | Scenario B (with G1, G2) F1 | B ROC-AUC |
|---|---|---|---|---|
| Dummy (majority) | 0.000 [0.000, 0.000] | 0.500 | 0.000 [0.000, 0.000] | 0.500 |
| Dummy (stratified) | 0.275 [0.103, 0.441] | 0.465 | 0.275 [0.103, 0.441] | 0.465 |
| Rule baseline | 0.512 [0.304, 0.689] | 0.655 | 0.852 [0.727, 0.945] | 0.895 |
| Logistic Regression | 0.596 [0.421, 0.734] | 0.724 | 0.808 [0.667, 0.909] | 0.959 |
| Random Forest | 0.588 [0.400, 0.741] | 0.768 | 0.852 [0.727, 0.945] | 0.965 |
| Neural Network (MLP) | 0.586 [0.419, 0.730] | 0.722 | 0.814 [0.681, 0.906] | 0.975 |

**Repeated-split study (Portuguese, 10 re-tuned splits): mean ± sd test F1 (Fail)**

| Model | Scenario A | Scenario B |
|---|---|---|
| Rule baseline | 0.502 ± 0.055 | 0.729 ± 0.068 |
| Logistic Regression | 0.463 ± 0.058 | 0.744 ± 0.050 |
| Random Forest | 0.497 ± 0.035 | 0.735 ± 0.058 |
| Neural Network (MLP) | 0.415 ± 0.064 | 0.657 ± 0.123 |


**Interpretation.** Early prediction beats chance but finds only about half of failing students. With G1/G2 the one-line rule *G2 < 10* is about as good on F1 as any learned model. **Neither algorithm is universally superior.** On the held-out Portuguese split the MLP has the highest F1 in both scenarios (in A within noise; in B by five fewer false alarms). Across 10 re-tuned splits RF is ahead in 8/10 splits in both scenarios and more stable (sign test p ≈ 0.11, not conclusive). On Mathematics, RF, logistic regression and the rule are at least as good as the MLP. The Mathematics run is a replication on largely the same students (382 overlap), not independent external validation. Early drivers: past failures, school, higher-education aspiration; later: G2 and G1. Full analysis: [report/Final_Technical_Report.pdf](report/Final_Technical_Report.pdf).

## Limitations and ethics (summary)

Small test sets (20 and 26 failing students) → wide intervals; two Portuguese schools in 2005–06 → no transfer to Saudi institutions without local data; sensitive attributes of minors → raw data kept out of Git, no re-identification; fairness slicing is under-powered, so no fairness claim is made; decision support with human oversight only. See report Sections 11–12.

## References (key)

- Cortez, P., & Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. *Proc. FUBUTEC 2008* (pp. 5–12). EUROSIS-ETI.
- Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324
- Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *JMLR, 12*, 2825–2830.

Full verified APA 7 list: [docs/literature_review.md](docs/literature_review.md).

## Generative-AI disclosure

Generative AI was used (ChatGPT for v1.0.0; Claude for v2.0.0) for design, code, execution, documentation and writing. All results come from executing this code; nothing was fabricated. See [AI_DISCLOSURE.md](AI_DISCLOSURE.md).

## License

Code: MIT ([LICENSE](LICENSE)). Data: © P. Cortez, CC BY 4.0, not redistributed here.
