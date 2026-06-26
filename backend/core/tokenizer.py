"""
core/tokenizer.py

Converts preprocessed C++ source code into a sequence of tokens.

Produces two outputs:
  - raw tokens: exact text, used later for highlighting/reporting
  - normalized tokens: identifiers replaced with 'ID', used for
    similarity comparison (robust to variable renaming)

Time complexity: O(n) where n = number of characters in source.
"""

import re

# Standard C++ keywords (covers C++11 through C++20 core set)
CPP_KEYWORDS = {
    "alignas", "alignof", "and", "and_eq", "asm", "auto", "bitand", "bitor",
    "bool", "break", "case", "catch", "char", "char8_t", "char16_t", "char32_t",
    "class", "compl", "concept", "const", "consteval", "constexpr", "constinit",
    "const_cast", "continue", "co_await", "co_return", "co_yield", "decltype",
    "default", "delete", "do", "double", "dynamic_cast", "else", "enum",
    "explicit", "export", "extern", "false", "float", "for", "friend", "goto",
    "if", "inline", "int", "long", "mutable", "namespace", "new", "noexcept",
    "not", "not_eq", "nullptr", "operator", "or", "or_eq", "private",
    "protected", "public", "register", "reinterpret_cast", "requires",
    "return", "short", "signed", "sizeof", "static", "static_assert",
    "static_cast", "struct", "switch", "template", "this", "thread_local",
    "throw", "true", "try", "typedef", "typeid", "typename", "union",
    "unsigned", "using", "virtual", "void", "volatile", "wchar_t", "while",
    "xor", "xor_eq",
    # common standard-library names students use constantly (not technically
    # keywords, but treat them like keywords so renaming "cin" is impossible
    # and they don't get flagged as plain identifiers)
    "include", "cin", "cout", "endl", "std", "vector", "string", "map",
    "set", "pair", "main",
}

# Multi-character operators must be matched before single-character ones,
# otherwise "==" would be tokenized as two separate "=" tokens.
MULTI_CHAR_OPERATORS = [
    "<<=", ">>=", "->*", "...",
    "<<", ">>", "<=", ">=", "==", "!=", "&&", "||", "++", "--",
    "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "::", "->", ".*",
]

# Regex pattern: order matters (longest/most specific alternatives first)
TOKEN_REGEX = re.compile(
    r"""
    (?P<STRING>"(?:\\.|[^"\\])*")          # string literal
    |(?P<CHAR>'(?:\\.|[^'\\])*')           # char literal
    |(?P<NUMBER>\d+\.\d+|\d+)              # int or float literal
    |(?P<IDENTIFIER>[A-Za-z_]\w*)          # identifier or keyword
    |(?P<MULTIOP>""" + "|".join(re.escape(op) for op in MULTI_CHAR_OPERATORS) + r""")
    |(?P<PUNCT>[^\s])                      # any single non-space symbol
    """,
    re.VERBOSE,
)


def tokenize(source_code: str):
    """
    Returns a list of (token_type, token_text) tuples.
    token_type is one of: STRING, CHAR, NUMBER, KEYWORD, IDENTIFIER, OPERATOR, PUNCT
    """
    tokens = []
    for match in TOKEN_REGEX.finditer(source_code):
        kind = match.lastgroup
        text = match.group()

        if kind == "IDENTIFIER" and text in CPP_KEYWORDS:
            kind = "KEYWORD"
        elif kind == "MULTIOP":
            kind = "OPERATOR"
        elif kind == "PUNCT" and text in "+-*/%=<>!&|^~":
            kind = "OPERATOR"

        tokens.append((kind, text))
    return tokens


def normalize_tokens(tokens):
    """
    Given raw (type, text) tuples, returns a list of strings where
    identifiers are replaced with a generic 'ID' placeholder, and
    literals are replaced with generic placeholders too (so changing
    5 to 6, or "hello" to "world", doesn't affect similarity).
    Keywords, operators, punctuation are kept as their exact text.
    """
    normalized = []
    for kind, text in tokens:
        if kind == "IDENTIFIER":
            normalized.append("ID")
        elif kind == "NUMBER":
            normalized.append("NUM")
        elif kind == "STRING":
            normalized.append("STR")
        elif kind == "CHAR":
            normalized.append("CHAR")
        else:
            normalized.append(text)
    return normalized


if __name__ == "__main__":
    sample = 'int sum = a + b; cout << "result: " << sum;'
    raw = tokenize(sample)
    print("---- RAW TOKENS ----")
    for kind, text in raw:
        print(f"{kind:12} {text}")

    print("\n---- NORMALIZED ----")
    print(normalize_tokens(raw))