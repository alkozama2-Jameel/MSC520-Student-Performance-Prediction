# Declaration of Generative-AI Assistance and External Material

**Student:** Jameel Salem Hamed Albalawi
**Course:** MSC 520 – Artificial Intelligence, Fall 2026, Fahad Bin Sultan University

This declaration is required by Sections 4 and 8 of the official project specification. It describes what was actually done.

## 1. Generative-AI tool used

| Tool | Provider | Period | Interface |
|---|---|---|---|
| ChatGPT | OpenAI | Nov 2026 (v1.0.0) and Dec 2026 (v2 review) | v1.0.0: helped draft the experimental design, source code, report and slides (as stated in the v1.0.0 README). December 2026: used by the student for planning (drafting requirements/prompts) and for an independent review of the v2 package. **The student must confirm and, if needed, correct this description of ChatGPT's role.** |
| Claude (Opus 5.5 model) via Claude Code projects | Anthropic | 13–15 December 2026 (v2.0.0) | Chat-based coding assistant that could execute code in a cloud container |

## 2. What Claude did for v2.0.0

| Activity | AI contribution | Student responsibility |
|---|---|---|
| Requirements analysis | Extracted requirements from the official PDF and course specification; drafted the traceability matrix | Checked every requirement against the official PDF |
| Research planning | Proposed research questions, scenarios A/B, primary metric (F1 for the Fail class) | Approved the dataset choice (Portuguese primary + Mathematics replication) and the conditions of the study |
| Literature search | Searched the web and checked bibliographic details (authors, year, venue, DOI) of every reference on publisher/indexing pages | Must open and read each cited paper before submission |
| Git commits | Made the v2 commits on branch `development-v2` under the student's GitHub identity, with a `Co-Authored-By: Claude` trailer on every commit; commit dates are the real dates | Must review each commit |
| Code development | Wrote the Python modules in `src/`, the tests in `tests/` and the notebook | Must read, run and be able to explain every module |
| Experiment execution | Ran `python -m src.main` in its cloud container (Linux, 4 CPU cores, Python 3.13); all numbers come from that run's output files | Must re-run the pipeline locally and confirm the numbers |
| Debugging | Fixed issues found during execution (e.g. pandas 3 string dtype detection, scikit-learn 1.10 `C` → `alpha` deprecation) | — |
| Visualisation | Wrote the plotting code | — |
| Documentation & writing | Drafted README, docs, technical report and slides | Must revise wording, verify claims and take ownership of the final text |
| Language editing | English academic style | — |
| Academic review | Critical self-review against the rubric; implemented the corrections raised in the student's independent review (absences sensitivity run, verdict wording, privacy) | Student decided which corrections to request |

Planning decisions (dataset choice, scenarios, repository policy, approval gates) were made by the student; Claude proposed options and the student chose. No AI-generated data, results, references or GitHub history were fabricated. Where a check could not be completed by the assistant (e.g. downloading directly from the UCI server, which was blocked in the AI's environment), this is stated explicitly in the relevant document.

## 3. External code, libraries, data and models

- **Dataset:** Cortez, P. (2008). *Student Performance* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T (CC BY 4.0).
- **Libraries:** scikit-learn (Pedregosa et al., 2011), NumPy, pandas, SciPy, Matplotlib, joblib, pytest (versions in `requirements.txt`). No code was copied from external repositories; library APIs are used as documented.
- **Overlap key:** the 13 attributes used to detect students present in both files follow the authors' `student-merge.R` script distributed with the dataset.
- **Pretrained models:** none.

## 4. Items the student must personally verify before submission

1. Re-download the data from UCI and confirm the SHA-256 digests (`data/README.md`).
2. Create a clean virtual environment, `pip install -r requirements.txt`, run `python -m pytest -q` and `python -m src.main`; compare `results/metrics/all_test_metrics.csv` with the report tables.
3. Read every reference in the report and confirm it supports the sentence where it is cited.
4. Read the report and slides fully, edit them in your own words where needed, and be able to explain every method, metric and result orally.
5. Review the `development-v2` branch, approve the merge into `main`, and create (or approve) the `v2.0.0` tag; make sure the instructor can open the repository.
6. Check that this declaration matches the university's current policy on generative AI.
