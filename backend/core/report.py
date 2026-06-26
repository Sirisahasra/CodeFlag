"""
core/report.py

Builds highlighted HTML versions of source code, marking exactly
which tokens were part of the LCS match (i.e. likely plagiarized
segments), based on the matched index pairs from similarity.py.

Time complexity: O(n) - one linear pass over the source characters.
"""

import html
from core.tokenizer import TOKEN_REGEX, CPP_KEYWORDS


def tokenize_with_positions(source_code: str):
    """
    Same tokenization logic as core/tokenizer.py, but additionally
    records each token's character start/end offset in the source
    string, so we can later map back to exact text spans.

    Returns a list of dicts: {type, text, start, end}
    """
    tokens = []
    for match in TOKEN_REGEX.finditer(source_code):
        kind = match.lastgroup
        text = match.group()
        start, end = match.start(), match.end()

        if kind == "IDENTIFIER" and text in CPP_KEYWORDS:
            kind = "KEYWORD"
        elif kind == "MULTIOP":
            kind = "OPERATOR"
        elif kind == "PUNCT" and text in "+-*/%=<>!&|^~":
            kind = "OPERATOR"

        tokens.append({"type": kind, "text": text, "start": start, "end": end})
    return tokens


def build_highlighted_html(source_code: str, tokens_with_positions, matched_indices_set):
    """
    Reconstructs the source code as an HTML string, wrapping every
    token whose index is in matched_indices_set with <mark>.

    Non-token characters (whitespace, etc. between tokens) and
    non-matched tokens are passed through untouched (but HTML-escaped
    for safety, since this gets rendered directly in the browser).
    """
    pieces = []
    last_end = 0

    for idx, token in enumerate(tokens_with_positions):
        start, end = token["start"], token["end"]

        gap = source_code[last_end:start]
        pieces.append(html.escape(gap))

        token_text = html.escape(source_code[start:end])

        if idx in matched_indices_set:
            pieces.append(f'<mark class="match">{token_text}</mark>')
        else:
            pieces.append(token_text)

        last_end = end

    pieces.append(html.escape(source_code[last_end:]))

    return "".join(pieces)