"""
tests/test_tokenizer.py

Unit tests for core/tokenizer.py
"""

import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.tokenizer import tokenize, normalize_tokens


def test_basic_tokenization():
    code = "int x = 5;"
    tokens = tokenize(code)
    kinds = [k for k, t in tokens]
    texts = [t for k, t in tokens]
    assert kinds == ["KEYWORD", "IDENTIFIER", "OPERATOR", "NUMBER", "PUNCT"]
    assert texts == ["int", "x", "=", "5", ";"]


def test_string_literal_is_single_token():
    code = 'cout << "hello world";'
    tokens = tokenize(code)
    string_tokens = [t for k, t in tokens if k == "STRING"]
    assert string_tokens == ['"hello world"']


def test_multi_char_operator_not_split():
    code = "if (a == b) { }"
    tokens = tokenize(code)
    texts = [t for k, t in tokens]
    assert "==" in texts
    # ensure '=' alone doesn't appear twice for the same comparison
    assert texts.count("=") == 0


def test_keyword_detection():
    code = "for (int i = 0; i < 10; i++) {}"
    tokens = tokenize(code)
    keyword_texts = [t for k, t in tokens if k == "KEYWORD"]
    assert "for" in keyword_texts
    assert "int" in keyword_texts


def test_normalization_replaces_identifiers_and_literals():
    code = "int total = 42;"
    tokens = tokenize(code)
    normalized = normalize_tokens(tokens)
    assert normalized == ["int", "ID", "=", "NUM", ";"]


def test_renamed_variables_produce_identical_normalized_tokens():
    code1 = "int sum = a + b;"
    code2 = "int total = x + y;"
    norm1 = normalize_tokens(tokenize(code1))
    norm2 = normalize_tokens(tokenize(code2))
    assert norm1 == norm2