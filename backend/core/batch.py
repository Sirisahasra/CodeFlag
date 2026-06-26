"""
core/batch.py

Handles comparison across many files at once. Each file is
preprocessed and tokenized exactly once, then compared pairwise
using the existing LCS-based similarity function.

If there are N files, there are N*(N-1)/2 unique pairs to compare
(combinations, since comparing A-B is the same as B-A).

Time complexity:
  - Preprocessing + tokenizing all files: O(N * L), where L is
    average file length in characters.
  - Pairwise LCS comparisons: O(N^2 * m * n) in the worst case,
    where m, n are token counts of the files being compared.
    This is the dominant cost as N grows.
"""

from itertools import combinations

from core.preprocessor import preprocess
from core.tokenizer import tokenize, normalize_tokens
from core.similarity import compare


def prepare_file(filename: str, source_code: str):
    """
    Runs the full single-file pipeline once: preprocess, tokenize,
    normalize. Returns a dict bundling everything needed for later
    pairwise comparisons, so we never redo this work per-pair.
    """
    clean_code = preprocess(source_code)
    raw_tokens = tokenize(clean_code)
    norm_tokens = normalize_tokens(raw_tokens)

    return {
        "filename": filename,
        "clean_code": clean_code,
        "norm_tokens": norm_tokens,
    }


def compare_all_pairs(files: list):
    """
    files: list of (filename, source_code) tuples.

    Returns a list of comparison results, one per unique pair,
    sorted by similarity_percent descending (most suspicious first).
    """
    prepared = [prepare_file(name, code) for name, code in files]

    results = []

    for file_a, file_b in combinations(prepared, 2):
        result = compare(file_a["norm_tokens"], file_b["norm_tokens"])

        results.append({
            "file1": file_a["filename"],
            "file2": file_b["filename"],
            "similarity_percent": result["similarity_percent"],
            "lcs_length": result["lcs_length"],
        })

    results.sort(key=lambda r: r["similarity_percent"], reverse=True)

    return results