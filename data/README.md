# Dataset: UCI Student Performance

| Item | Value |
|---|---|
| Name | Student Performance |
| Creator | Paulo Cortez (University of Minho, Portugal) |
| Repository | UCI Machine Learning Repository, dataset id 320 |
| DOI | https://doi.org/10.24432/C5TG7T |
| License | Creative Commons Attribution 4.0 International (CC BY 4.0) |
| Original study | Cortez, P., & Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. In A. Brito & J. Teixeira (Eds.), *Proceedings of the 5th Future Business Technology Conference (FUBUTEC 2008)* (pp. 5–12). EUROSIS. |
| Collection | Two public secondary schools (Gabriel Pereira "GP", Mousinho da Silveira "MS"), Alentejo region, Portugal, school year 2005–2006; school reports plus a student questionnaire |
| Files used | `student-por.csv` (Portuguese language, 649 rows) and `student-mat.csv` (Mathematics, 395 rows); 33 columns each; `;` separator |

APA 7 citation: Cortez, P. (2008). *Student Performance* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T

## Files expected in this folder

The pipeline reads `data/raw/student-por.csv` and `data/raw/student-mat.csv`. **The CSV files are not committed to Git** (see `.gitignore`): although the licence (CC BY 4.0) would allow redistribution, they describe real minors, and the project specification asks not to upload sensitive data. Download them with the steps below. Their SHA-256 digests are pinned in `config/experiment_config.json` and checked every time the pipeline loads them, so a different file version is detected immediately:

| File | SHA-256 |
|---|---|
| student-por.csv | `a7594a11d7771c0efe1a740824e0e833da9c4cad07c39a9766a874575563fb3f` |
| student-mat.csv | `e47f9ee225e1ee6e69b7564e6dac7123e80b8486677fe111f351964cef5dec80` |

**Provenance note (honest disclosure).** The environment in which the reported experiments were executed could not reach `archive.ics.uci.edu`, so the files used were obtained from two independent public mirrors on GitHub (`avehtari/ROS-Examples`, `cfgranda/ps4ds`). Both mirrors gave byte-identical files whose row/column counts match the UCI page (649 Portuguese records, 33 attributes). **The student must download the official UCI archive and confirm that the digests match** before submission. If they do not match, the loader stops with an error, and the experiments must be re-run on the official files.

## Re-downloading from the official source

> The download URL below follows the UCI site's pattern but could not be tested from the AI environment; if it fails, use the *Download* button on https://archive.ics.uci.edu/dataset/320/student+performance. Windows steps: `docs/reproducibility.md`.

```bash
# from the repository root (Linux/macOS; on Windows use a browser + 7-Zip/Explorer)
mkdir -p data/download && cd data/download
curl -L -o uci.zip "https://archive.ics.uci.edu/static/public/320/student+performance.zip"
unzip -o uci.zip          # yields student.zip (nested archive)
unzip -o student.zip      # yields student-mat.csv, student-por.csv, student.txt, student-merge.R
sha256sum student-por.csv student-mat.csv   # must equal the digests above
cp student-por.csv student-mat.csv ../raw/
```

(On Windows PowerShell use `Get-FileHash raw\student-por.csv -Algorithm SHA256`.) If the digests differ, the loader stops with a clear error rather than silently producing different results.

## Variables (from the UCI description, `student.txt`)

| Variable | Meaning | Type / range |
|---|---|---|
| school | GP or MS | binary |
| sex | F or M | binary |
| age | 15–22 | numeric |
| address | U (urban) / R (rural) | binary |
| famsize | LE3 / GT3 | binary |
| Pstatus | parents living together (T) or apart (A) | binary |
| Medu, Fedu | mother's / father's education (0 none … 4 higher) | ordinal 0–4 |
| Mjob, Fjob | parent's job (teacher, health, services, at_home, other) | nominal |
| reason | reason to choose school | nominal |
| guardian | mother, father, other | nominal |
| traveltime | home-to-school travel time (1 <15 min … 4 >1 h) | ordinal 1–4 |
| studytime | weekly study time (1 <2 h … 4 >10 h) | ordinal 1–4 |
| failures | past class failures (n if 1≤n<3, else 4) | numeric 0–4 |
| schoolsup, famsup, paid | extra school / family support, extra paid classes | binary |
| activities, nursery, higher, internet, romantic | extra-curricular, attended nursery, wants higher education, internet at home, in a relationship | binary |
| famrel, freetime, goout, health | family relations, free time, going out, health (1–5) | ordinal 1–5 |
| Dalc, Walc | workday / weekend alcohol consumption (1–5) | ordinal 1–5 |
| absences | number of school absences | numeric 0–93 |
| G1, G2 | first / second period grade | 0–20 |
| G3 | final grade (**target source only**) | 0–20 |

## Target used in this project

`fail = 1 if G3 < 10 else 0`. In the Portuguese 0–20 scale, 10 is the pass mark, and the same binary split was used by Cortez and Silva (2008). **G3 is never a feature.** G1 and G2 are used only in Scenario B (later-stage prediction).

## Data quality (verified by `src/data_loader.py`, see `results/metrics/data_profile.json`)

- No missing values; no exact duplicate rows in either file.
- Portuguese: 100/649 fail (15.4 %); 15 students have G3 = 0.
- Mathematics: 130/395 fail (32.9 %); 38 students have G3 = 0.
- G3 = 0 most likely denotes students who did not sit the final assessment (the documentation does not say); they are kept because removing them would hide exactly the students an early-warning system must find.
- **Overlap between files:** there is no student ID. Using the 13-attribute key from the authors' own merge script, 382 record pairs match (≈370 Mathematics rows, ≈374 Portuguese rows), consistent with the note in `student.txt` (distributed with the data) that "there are several (382) students that belong to both datasets". The two files are therefore *not* independent samples, so the Mathematics experiment is a *replication on a different outcome for largely the same students*, not an external validation. The files are never merged.

## Privacy and sensitive attributes

The data contain sensitive attributes of minors (sex, age, alcohol use, romantic relationships, family status, health). They are anonymised but quasi-identifying in combination (school + sex + age + address + parents' jobs). Do not attempt re-identification, do not join with other sources, and do not use the data outside research and teaching.

**Published outputs.** Only aggregated results are published. Per-student test predictions (`results/metrics/test_predictions_*.csv`: row index, true label, model scores) are generated locally by `python -m src.main` but are excluded from the repository from v2.0.0 onwards, because combined with the public data they would attach model risk scores to identifiable records. They remain in the history of one earlier commit (`5fc232b`), which was not rewritten in order to preserve authentic history. Fairness and error-analysis files contain only group-level statistics.
