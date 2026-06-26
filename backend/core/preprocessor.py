"""
core/preprocessor.py

Removes comments from C++ source code while preserving string/char
literals exactly as written (so "// not a comment" stays intact).

Uses a single-pass state machine -> O(n) time, O(n) space.
"""

# States the scanner can be in
NORMAL = "NORMAL"
IN_STRING = "IN_STRING"
IN_CHAR = "IN_CHAR"
IN_LINE_COMMENT = "IN_LINE_COMMENT"
IN_BLOCK_COMMENT = "IN_BLOCK_COMMENT"


def remove_comments(source_code: str) -> str:
    """
    Strips // line comments and /* block */ comments from C++ source,
    without touching the contents of string or char literals.
    """
    result = []          # collected output characters
    state = NORMAL
    i = 0
    n = len(source_code)

    while i < n:
        char = source_code[i]
        next_char = source_code[i + 1] if i + 1 < n else ""

        if state == NORMAL:
            if char == "/" and next_char == "/":
                state = IN_LINE_COMMENT
                i += 2
                continue
            elif char == "/" and next_char == "*":
                state = IN_BLOCK_COMMENT
                i += 2
                continue
            elif char == '"':
                state = IN_STRING
                result.append(char)
                i += 1
                continue
            elif char == "'":
                state = IN_CHAR
                result.append(char)
                i += 1
                continue
            else:
                result.append(char)
                i += 1
                continue

        elif state == IN_STRING:
            result.append(char)
            if char == "\\":
                if next_char:
                    result.append(next_char)
                    i += 2
                    continue
            elif char == '"':
                state = NORMAL
            i += 1
            continue

        elif state == IN_CHAR:
            result.append(char)
            if char == "\\":
                if next_char:
                    result.append(next_char)
                    i += 2
                    continue
            elif char == "'":
                state = NORMAL
            i += 1
            continue

        elif state == IN_LINE_COMMENT:
            if char == "\n":
                state = NORMAL
                result.append(char)
            i += 1
            continue

        elif state == IN_BLOCK_COMMENT:
            if char == "*" and next_char == "/":
                state = NORMAL
                i += 2
                continue
            i += 1
            continue

    return "".join(result)


def normalize_whitespace(source_code: str) -> str:
    """
    Collapses blank lines and trims each line. Tokenizer handles
    the rest of the whitespace splitting later.
    """
    lines = source_code.split("\n")
    cleaned_lines = [line.strip() for line in lines if line.strip() != ""]
    return "\n".join(cleaned_lines)


def preprocess(source_code: str) -> str:
    """
    Full preprocessing pipeline: remove comments, then normalize whitespace.
    """
    no_comments = remove_comments(source_code)
    return normalize_whitespace(no_comments)


if __name__ == "__main__":
    sample = '''int x = 5; // initialize x
/* this is
   multi-line */
string s = "// not a comment";
'''
    print("---- BEFORE ----")
    print(sample)
    print("---- AFTER ----")
    print(preprocess(sample))