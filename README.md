# Predicting mathematics failure

MSC 520 Artificial Intelligence, Fall 2026. This project compares Random Forest and MLP on UCI mathematics records, with and without first-period grades. The positive class is final grade below 10/20.

## Setup and run

Use Python 3.11 or newer with the pinned dependencies. Follow [data access instructions](data/README.md).

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python src/experiment.py --data data/student-mat.csv --output results
```

Run on a CPU. No GPU or cloud service is required. Record the Python version and actual hardware used in the report. See [results outputs](results/README.md).

## Main results

On the fixed 79-record holdout, Random Forest achieved failure-class F1 of 0.513 without period grades and 0.786 with G1. The grade-only rule achieved 0.731. The forest detected 22 of 26 failures versus 19 for the rule, with 8 versus 7 false alerts. The paired F1 interval for their difference included zero. The documented run used the public mirror described in data/README.md.

## Attribution and AI assistance

The original dataset and study are cited in the report and dataset instructions. The implementation uses scikit-learn, pandas, NumPy, and Matplotlib. ChatGPT helped draft the experimental design, source code, report and slides. The student should record any further assistance and independently verify and explain the code and reported outputs before submission.
