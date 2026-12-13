"""Approximate identification of students present in both subject files.

The UCI files carry no student ID. The dataset authors' own merge script
(student-merge.R, distributed with the data) matches records on 13
demographic/family attributes; we use the same key. Matches are therefore
*probable* duplicates, not confirmed identities.
"""
from __future__ import annotations

import pandas as pd

MERGE_KEY = ["school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
             "Mjob", "Fjob", "reason", "nursery", "internet"]


def overlap_summary(por: pd.DataFrame, mat: pd.DataFrame) -> dict:
    merged = por.merge(mat, on=MERGE_KEY, suffixes=("_por", "_mat"))
    key_dup_por = int(por.duplicated(MERGE_KEY).sum())
    key_dup_mat = int(mat.duplicated(MERGE_KEY).sum())
    out = {
        "merge_key": MERGE_KEY,
        "matched_pairs": int(len(merged)),
        "por_rows_with_key_duplicates": key_dup_por,
        "mat_rows_with_key_duplicates": key_dup_mat,
        "mat_rows_matched": int(mat.merge(por[MERGE_KEY].drop_duplicates(), on=MERGE_KEY).shape[0]),
        "por_rows_matched": int(por.merge(mat[MERGE_KEY].drop_duplicates(), on=MERGE_KEY).shape[0]),
    }
    if len(merged):
        fail_por = merged["G3_por"].astype(int) < 10
        fail_mat = merged["G3_mat"].astype(int) < 10
        out["matched_fail_agreement"] = float((fail_por == fail_mat).mean())
    return out
