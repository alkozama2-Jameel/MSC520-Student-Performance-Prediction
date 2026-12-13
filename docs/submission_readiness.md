# Submission Readiness Report – MSC 520 Individual Project

Prepared 13 Dec 2026, ~00:00 Riyadh time (14 Dec). Deadline: **15 Dec 2026**.

## 1. Repository

| Item | Status |
|---|---|
| URL | https://github.com/alkozama2-Jameel/MSC520-Student-Performance-Prediction (public) |
| `main` | Restored to the original v1.0.0 commit `5d337fc` (21 Nov 2026, unchanged SHA and date) |
| `development-v2` | All v2 work (pushed). **Not merged** into `main` – awaiting your approval |
| Tag `v1.0.0` | Exists in the local clone; **could not be pushed from the AI environment** (tag pushes are blocked) → you push it (commands below) |
| Tag `v2.0.0` | **Not created** – awaiting your approval |
| Old repo `MSC520-Math-Failure-Prediction` | No longer reachable (deleted or made private). If its URL was already given to the instructor, send the new URL |

### Commit history on `development-v2` (real dates, 13 Dec 2026)

```
5d337fc  Add MSC 520 project files                                  (21 Nov, v1.0.0)
08aa4c7  Archive v1.0.0 files and add audit of the previous release
9f1a01f  Add configuration, validated data loader and dataset documentation
4c9ac2c  Add leakage-safe preprocessing, baselines, Random Forest and MLP
f5a173e  Add evaluation, explainability, fairness and experiment runner
165e41e  Add automated tests for data integrity, leakage guards and models
5fc232b  Add executed experiment results, figures, logs and analysis notebook
5088d81  Add technical report and presentation generated from results
caa456a  Add README, documentation, AI disclosure and changelog for v2.0.0
34203e4  Point documentation, report and slides to the new repository URL
```

## 2. Actual results (executed run, seed 42; `results/metrics/`)

| Portuguese, test set (130 students, 20 failing) | Scenario A F1 (Fail) | Scenario B F1 (Fail) |
|---|---|---|
| Stratified dummy | 0.051 | 0.051 |
| Rule baseline (A: past failure; B: G2 < 10) | 0.389 | 0.735 |
| Logistic regression | 0.431 | 0.692 |
| Random Forest | 0.417 [0.229, 0.577] | 0.694 [0.526, 0.821] |
| MLP | 0.435 [0.242, 0.600] | 0.773 [0.615, 0.897] |
| 10 re-tuned splits, mean F1: RF vs MLP | 0.497 vs 0.415 (RF ahead 8/10) | 0.735 vs 0.657 (RF ahead 8/10) |

Verdict: no universal winner. The MLP is best on the held-out Portuguese split; RF is ahead in 8/10 re-tuned resplits and more stable (p ≈ 0.11); on Mathematics RF, LR and the rule are competitive; with G2 a one-line rule is as good on F1.

## 3. Deliverables

| Deliverable | Location | Status |
|---|---|---|
| Source code (12 modules) + 11 tests | `src/`, `tests/` | Done, tests pass |
| Executed notebook | `notebooks/student_performance_analysis.ipynb` | Done |
| Results, 28 figures, logs | `results/` | Done |
| Report (12 body pages) | `report/Final_Technical_Report.pdf` + `.docx` | Done (please edit into your own voice) |
| Slides (10, with notes) | `slides/Final_Presentation.pptx` + `.pdf` | Done |
| README, data/README, LICENSE, .gitignore, requirements | root | Done |
| AI disclosure, CHANGELOG, v1 audit | root, `docs/` | Done |
| Methodology, architecture (Mermaid), reproducibility, literature (21 verified refs), traceability + rubric audit, oral-defence Q&A (32) | `docs/` | Done |

Rubric self-assessment: 80–91 / 100 (see `docs/requirements_traceability.md`); GitHub criterion stays PENDING until merge + tag.

## 4. Outstanding issues

1. Approve merge of `development-v2` into `main` and the `v2.0.0` tag.
2. Push tag `v1.0.0` (and `v2.0.0`) from your computer – the AI environment cannot push tags.
3. Download the official UCI files and confirm the SHA-256 digests (`data/README.md`).
4. Re-run `python -m pytest -q` and `python -m src.main` on your machine.
5. Read the report, slides and every cited paper; rehearse with `docs/oral_defense_qa.md`.
6. Confirm the instructor has the new repository URL.

## 5. Commands for you (after you approve)

```bash
git clone https://github.com/alkozama2-Jameel/MSC520-Student-Performance-Prediction.git
cd MSC520-Student-Performance-Prediction
git tag v1.0.0 5d337fccd74b95cd63664987b1483dea41c617cc     # restore the original v1 tag
git checkout main && git merge --ff-only origin/development-v2
git push origin main
git tag -a v2.0.0 -m "Final submission: MSC 520 v2.0.0"
git push origin v1.0.0 v2.0.0
```
(`--ff-only` works because `main` is the v1.0.0 commit and `development-v2` is built on top of it: no history is rewritten.)

## 6. Academic-integrity disclosure

Generative AI was used: ChatGPT for v1.0.0 and Claude (Anthropic) for v2.0.0. Claude designed, coded, executed, documented and drafted the report and slides. All results come from executed code; no results, references or commits were fabricated. Commits carry a `Co-Authored-By: Claude` trailer. You remain responsible for understanding and verifying the work.

## 7. Human verification checklist

- [ ] SHA-256 of the official UCI files matches
- [ ] Tests and full run reproduce `results/metrics/all_test_metrics.csv`
- [ ] Report and slides read, edited and understood; numbers match `results/`
- [ ] Each reference opened and checked
- [ ] AI_DISCLOSURE.md reflects your actual use and the university policy
- [ ] Merge + tags pushed; repository opens in a private browser window
- [ ] Instructor has the correct URL
- [ ] Oral-defence questions rehearsed
