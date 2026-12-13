# Reproducibility Protocol

## Environment used for the reported results

Values are written automatically to `results/experiment_logs/environment.json` at run time.

| Item | Value |
|---|---|
| OS | Linux x86_64 (cloud container, glibc 2.39) |
| CPU | 4 cores; no GPU needed |
| RAM | < 1 GB used (15 GB available) |
| Python | 3.13.x |
| Libraries | see `requirements.txt` (scikit-learn 1.10.0, pandas 3.0.5, numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2) |
| Runtime | full protocol 1,387 s (≈ 23 min) on 4 cores in the reported run; `--quick` ≈ 2–3 min |

Minimum hardware: any 64-bit machine with 2 CPU cores and 2 GB RAM (runtime scales roughly inversely with core count).

## Steps

```bash
git clone https://github.com/alkozama2-Jameel/MSC520-Student-Performance-Prediction.git && cd MSC520-Student-Performance-Prediction && git checkout development-v2

python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                                     # 11 tests, < 10 s
python -m src.main --quick                              # optional smoke test
python -m src.main                                      # full experiments
```

Download the two CSV files into `data/raw/` first (they are not in Git; see `data/README.md`). They are verified by SHA-256 at load time.

## Seeds and determinism

- Global seed `random_seed = 42` (config) is used for the train/test split, `StratifiedKFold` shuffling, `RandomizedSearchCV` sampling, every model's `random_state`, bootstrap resampling and permutation importance.
- Repeated-split study uses seeds 100–109.
- Results are deterministic for a given library version and platform. Different BLAS builds or library versions can change MLP results in the last decimals; timings will always differ across machines.

## Configuration

All settings live in `config/experiment_config.json`: target threshold (10), scenarios, test size (0.2), CV folds (5), search budgets (LogReg 20, RF 40, MLP 40 iterations), decision threshold (0.5), bootstrap resamples (2000), permutation repeats (30), repeated-split settings, fairness attributes. Search spaces are in `src/baseline.py`, `src/random_forest.py`, `src/neural_network.py`.

## Outputs

| Path | Content |
|---|---|
| `results/metrics/data_profile.json` | dataset statistics and por/mat overlap |
| `results/metrics/all_test_metrics.csv` | every model × dataset × scenario, all metrics, CIs, best hyperparameters, timings |
| `results/metrics/cv_folds_*.csv` | per-fold CV F1 of selected configurations |
| `results/metrics/test_predictions_*.csv` | per-student test predictions and scores |
| `results/metrics/paired_bootstrap_*.json` | paired differences between models |
| `results/metrics/permutation_importance_*.csv`, `rf_mdi_importance_*.csv`, `importance_agreement_*.json` | explainability |
| `results/metrics/fairness_*.csv` | subgroup recall/FPR with Wilson CIs |
| `results/metrics/error_analysis_*.csv` | profiles of FN/FP/TP/TN students |
| `results/metrics/repeated_splits_*.csv` | 10-seed variability study |
| `results/figures/*.png` | all figures used in the report and slides |
| `results/experiment_logs/` | timestamped run log and environment snapshot |

## Known limitations of reproducibility

- Timing figures depend on hardware and background load.
- The data were obtained from byte-identical mirrors in the AI's environment; confirm against UCI (see `data/README.md`).
