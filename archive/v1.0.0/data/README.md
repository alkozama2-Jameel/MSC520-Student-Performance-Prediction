# Data access and provenance

Cortez, P. (2008). Student Performance [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T

Download via https://archive.ics.uci.edu/dataset/320/student+performance, extract the archive (and any nested student.zip), and place the semicolon-delimited mathematics file at `data/student-mat.csv`. Use that file alone. UCI states CC BY 4.0. The CSV stays out of Git. The experiment records the file SHA-256 so the exact source version can be verified.

## Version used for the documented run

The official endpoint timed out in the execution environment. The run used a public mirror at https://github.com/jason1yuan/Student-Performance-Data/raw/refs/heads/main/student-mat.csv. It was converted from comma-separated to semicolon-separated format without changing cell values or row order. Its shape (395 × 33) and class counts (265 pass and 130 fail) matched the published dataset. Full row-level equivalence with the official download has yet to be verified.

To reproduce the documented run with the mirror, save it as `mirror.csv` outside the repository and normalize the delimiter using `python -c "import pandas as pd; pd.read_csv('mirror.csv').to_csv('data/student-mat.csv', sep=';', index=False)"` from the repository root. Compare its SHA-256 with `results/run_metadata.json`. For the official copy, normalize the delimiter in the same way using `pd.read_csv(..., sep=';')` before comparing hashes. A file hash can also differ with line endings or row order, so use a cell-by-cell comparison if needed. The bundle excludes student-level source data.
