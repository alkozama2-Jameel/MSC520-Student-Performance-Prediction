# Audit of release v1.0.0 (commit 5d337fc, 21 Nov 2026)

Audited on 13 Dec 2026 before any change was made. v1.0.0 and its commit are preserved unchanged in Git history; its files were moved (not deleted) to `archive/v1.0.0/` so they stay browsable on the `development-v2` branch.

| Component (v1.0.0) | Finding | Decision | Reason |
|---|---|---|---|
| `src/experiment.py` (single script) | Correct leakage practice (Pipeline + ColumnTransformer, stratified split, CV-only tuning, paired bootstrap for F1). But only **4 features** (school, age, failures, nursery) in Scenario A and +G1 in Scenario B, with no justification for discarding the other 26 attributes; Mathematics only; GridSearch of 6 settings per model; MLP not class-weighted while RF also unweighted; no ROC/PR-AUC, no explainability, no fairness, no tests | **Replaced** by modular `src/` package | Feature restriction is not defensible for RQ3; rubric requires method justification, explainability and ethics evidence |
| Paired bootstrap idea, majority baseline, "G1 < 10" rule baseline | Sound ideas | **Reused (re-implemented)** | Rule baseline generalised (failures ≥ 1 for A, G2 < 10 for B), paired bootstrap extended to F1, BA, ROC-AUC, PR-AUC |
| `data/README.md` | Good provenance honesty; CSV kept out of Git | **Improved and kept policy** | Added variable dictionary, SHA-256 of both files, overlap analysis, privacy notes |
| Data version | v1 used a converted (comma→semicolon) mirror with an unverified hash `25463499…` | **Replaced** | v2 uses byte-identical copies from two independent mirrors, pinned by SHA-256; still to be confirmed against UCI by the student |
| `results/` | Valid for v1's design only | **Archived** | Superseded by the v2 protocol; kept for transparency |
| `report/MSC520_Technical_Report.pdf`, `slides/MSC520_Presentation.pptx` | Describe the v1 Math-only, 4-feature study | **Archived, replaced** | Must match v2 results |
| `requirements.txt` | Pinned (sklearn 1.8.0, pandas 2.2.3) | **Updated** | v2 was executed with sklearn 1.10.0, pandas 3.0.5 |
| AI assistance note in README | States ChatGPT helped draft design, code, report and slides | **Carried into `AI_DISCLOSURE.md`** | Full, honest disclosure of all tools used across both versions |
| `SUBMISSION_CHECKLIST.md` | Useful Arabic checklist; contains a link to a private ChatGPT file library | **Archived** | The private link is not useful to the instructor |
| LICENSE | Missing | **Added (MIT, code only)** | Spec lists LICENSE "if appropriate" |
| Tests, notebook, docs | Missing | **Added** | Spec requires src/ and/or notebooks; rubric rewards documentation and reproducibility |
