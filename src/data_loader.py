"""Loading, validation and target construction for the UCI Student Performance data.

Source: Cortez, P. (2008). Student Performance [Dataset]. UCI Machine Learning
Repository. https://doi.org/10.24432/C5TG7T (CC BY 4.0).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

from .config import PROJECT_ROOT

# Expected schema taken from the UCI variable description (student.txt).
NUMERIC_COLUMNS = [
    "age", "Medu", "Fedu", "traveltime", "studytime", "failures", "famrel",
    "freetime", "goout", "Dalc", "Walc", "health", "absences", "G1", "G2", "G3",
]
CATEGORICAL_COLUMNS = [
    "school", "sex", "address", "famsize", "Pstatus", "Mjob", "Fjob", "reason",
    "guardian", "schoolsup", "famsup", "paid", "activities", "nursery", "higher",
    "internet", "romantic",
]
EXPECTED_COLUMNS = set(NUMERIC_COLUMNS) | set(CATEGORICAL_COLUMNS)
VALUE_RANGES = {
    "age": (15, 22), "Medu": (0, 4), "Fedu": (0, 4), "traveltime": (1, 4),
    "studytime": (1, 4), "failures": (0, 4), "famrel": (1, 5), "freetime": (1, 5),
    "goout": (1, 5), "Dalc": (1, 5), "Walc": (1, 5), "health": (1, 5),
    "absences": (0, 93), "G1": (0, 20), "G2": (0, 20), "G3": (0, 20),
}
TARGET = "fail"


def sha256_of(path: Path) -> str:
    """Return the SHA-256 hex digest of a file (used to verify data provenance)."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_raw(dataset: str, config: dict, verify_checksum: bool = True) -> pd.DataFrame:
    """Load one subject file ('por' or 'mat') and validate its schema and values."""
    files = config["data"]["files"]
    if dataset not in files:
        raise ValueError(f"Unknown dataset '{dataset}'. Expected one of {sorted(files)}")
    path = PROJECT_ROOT / config["data"]["raw_dir"] / files[dataset]
    if not path.exists():
        raise FileNotFoundError(
            f"{path} is missing. Follow data/README.md to download the UCI files."
        )
    if verify_checksum:
        expected = config["data"]["sha256"][dataset]
        actual = sha256_of(path)
        if actual != expected:
            raise ValueError(
                f"Checksum mismatch for {path.name}: expected {expected}, got {actual}. "
                "The file differs from the version used in the reported experiments."
            )
    df = pd.read_csv(path, sep=config["data"]["separator"])
    validate(df)
    return df


def validate(df: pd.DataFrame) -> None:
    """Raise ValueError if the frame does not match the documented UCI schema."""
    missing = EXPECTED_COLUMNS - set(df.columns)
    extra = set(df.columns) - EXPECTED_COLUMNS
    if missing or extra:
        raise ValueError(f"Schema mismatch. Missing: {sorted(missing)}; unexpected: {sorted(extra)}")
    if df.isna().any().any():
        raise ValueError("Unexpected missing values found; the UCI files contain none.")
    for col in NUMERIC_COLUMNS:
        values = pd.to_numeric(df[col], errors="raise")
        low, high = VALUE_RANGES[col]
        if values.min() < low or values.max() > high:
            raise ValueError(f"Column {col} outside documented range [{low}, {high}]")


def add_target(df: pd.DataFrame, threshold: int) -> pd.DataFrame:
    """Add the binary target: 1 = Fail (G3 < threshold), 0 = Pass."""
    out = df.copy()
    for col in ("G1", "G2", "G3"):
        out[col] = pd.to_numeric(out[col])
    out[TARGET] = (out["G3"] < threshold).astype(int)
    return out


def features_and_target(df: pd.DataFrame, drop_columns: list[str]) -> tuple[pd.DataFrame, pd.Series]:
    """Split a frame into X and y. G3 and the target are always excluded from X."""
    always_drop = {"G3", TARGET}
    X = df.drop(columns=sorted(set(drop_columns) | always_drop))
    if "G3" in X.columns or TARGET in X.columns:  # defensive leakage guard
        raise AssertionError("Target leakage: G3 or target present in features")
    return X, df[TARGET]


def data_profile(df: pd.DataFrame) -> dict:
    """Summary statistics reported in the EDA section."""
    return {
        "n_rows": int(len(df)),
        "n_columns_raw": int(df.shape[1]),
        "n_missing": int(df.isna().sum().sum()),
        "n_duplicate_rows": int(df.duplicated().sum()),
        "fail_count": int(df[TARGET].sum()) if TARGET in df else None,
        "fail_rate": float(df[TARGET].mean()) if TARGET in df else None,
        "g3_zero_count": int((pd.to_numeric(df["G3"]) == 0).sum()),
    }
