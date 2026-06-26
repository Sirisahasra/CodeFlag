"""
tests/test_similarity.py

Unit tests for core/similarity.py
"""

import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.similarity import lcs_length, similarity_score, compare


def test_identical_sequences_full_match():
    a = ["int", "ID", "=", "NUM", ";"]
    b = ["int", "ID", "=", "NUM", ";"]
    assert lcs_length(a, b) == 5
    assert similarity_score(a, b) == 100.0


def test_completely_different_sequences():
    a = ["int", "ID", ";"]
    b = ["float", "STR", "}"]
    assert lcs_length(a, b) == 0
    assert similarity_score(a, b) == 0.0


def test_partial_overlap_with_insertion():
    a = ["int", "ID", "=", "NUM", ";", "cout", "ID"]
    b = ["int", "ID", "=", "NUM", ";", "ID", "=", "NUM", ";", "cout", "ID"]
    assert lcs_length(a, b) == 7


def test_empty_sequences():
    assert similarity_score([], []) == 100.0
    assert similarity_score([], ["int"]) == 0.0
    assert similarity_score(["int"], []) == 0.0


def test_backtracking_returns_correct_index_pairs():
    a = ["x", "y", "z"]
    b = ["x", "z"]
    result = compare(a, b)
    assert result["lcs_length"] == 2
    # x matches at (0,0), z matches at (2,1)
    assert result["matched_indices"] == [(0, 0), (2, 1)]


def test_matched_indices_are_in_increasing_order():
    a = ["a", "b", "c", "d"]
    b = ["b", "a", "c", "d"]
    result = compare(a, b)
    indices_a = [pair[0] for pair in result["matched_indices"]]
    indices_b = [pair[1] for pair in result["matched_indices"]]
    assert indices_a == sorted(indices_a)
    assert indices_b == sorted(indices_b)