"""
tests/test_preprocessor.py

Unit tests for core/preprocessor.py
"""

import sys
import os

# Allows "from core.preprocessor import ..." to work when running
# pytest from the backend/ folder.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.preprocessor import remove_comments, normalize_whitespace, preprocess


def test_removes_line_comment():
    code = "int x = 5; // comment"
    result = remove_comments(code)
    assert "comment" not in result
    assert "int x = 5;" in result


def test_removes_block_comment():
    code = "int x = 5; /* this is\n a block comment */ int y = 2;"
    result = remove_comments(code)
    assert "block comment" not in result
    assert "int y = 2;" in result


def test_preserves_string_with_slashes():
    code = 'string s = "http://example.com"; // real comment'
    result = remove_comments(code)
    assert "http://example.com" in result
    assert "real comment" not in result


def test_preserves_escaped_quote_in_string():
    code = 'string s = "say \\"hi\\""; // comment'
    result = remove_comments(code)
    assert 'say \\"hi\\"' in result
    assert "comment" not in result


def test_normalize_whitespace_removes_blank_lines():
    code = "int x = 5;\n\n\nint y = 10;\n"
    result = normalize_whitespace(code)
    assert result == "int x = 5;\nint y = 10;"


def test_full_preprocess_pipeline():
    code = '''int x = 5; // init
/* block
comment */
string s = "// not a comment";
'''
    result = preprocess(code)
    assert "init" not in result
    assert "block" not in result
    assert '"// not a comment"' in result