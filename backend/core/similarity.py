"""
core/similarity.py

Computes similarity between two token sequences using LCS
(Longest Common Subsequence), and backtracks through the DP table
to identify exactly which tokens matched (needed for highlighting).

Time complexity: O(m*n)
Space complexity: O(m*n)
"""


def compute_lcs_table(seq_a, seq_b):
    """
    Builds the standard LCS DP table.
    dp[i][j] = length of LCS of seq_a[0:i] and seq_b[0:j]
    """
    m, n = len(seq_a), len(seq_b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if seq_a[i - 1] == seq_b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    return dp


def backtrack_lcs(seq_a, seq_b, dp):
    """
    Walks the DP table from dp[m][n] back to dp[0][0] to recover
    the actual matching indices (not just the length).

    Returns a list of (index_in_a, index_in_b) pairs for each
    matched token, in order.
    """
    matches = []
    i, j = len(seq_a), len(seq_b)

    while i > 0 and j > 0:
        if seq_a[i - 1] == seq_b[j - 1]:
            matches.append((i - 1, j - 1))
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1

    matches.reverse()  # we built it backwards, so reverse to correct order
    return matches


def lcs_length(seq_a, seq_b):
    """Convenience function: just the LCS length."""
    dp = compute_lcs_table(seq_a, seq_b)
    return dp[-1][-1]


def similarity_score(seq_a, seq_b):
    """
    Returns similarity percentage between two token sequences using
    the Dice-coefficient-style formula:
        (2 * LCS_length) / (len(A) + len(B)) * 100
    """
    if not seq_a and not seq_b:
        return 100.0  # two empty files are trivially identical
    if not seq_a or not seq_b:
        return 0.0

    lcs_len = lcs_length(seq_a, seq_b)
    score = (2 * lcs_len) / (len(seq_a) + len(seq_b)) * 100
    return round(score, 2)


def compare(seq_a, seq_b):
    """
    Full comparison: returns a dict with the similarity score,
    LCS length, and matched index pairs (for highlighting later).
    """
    dp = compute_lcs_table(seq_a, seq_b)
    lcs_len = dp[-1][-1]
    matches = backtrack_lcs(seq_a, seq_b, dp)

    if len(seq_a) + len(seq_b) == 0:
        score = 100.0
    else:
        score = round((2 * lcs_len) / (len(seq_a) + len(seq_b)) * 100, 2)

    return {
        "similarity_percent": score,
        "lcs_length": lcs_len,
        "matched_indices": matches,  # list of (index_in_a, index_in_b)
    }


if __name__ == "__main__":
    a = ["int", "ID", "=", "NUM", ";", "cout", "ID"]
    b = ["int", "ID", "=", "NUM", ";", "ID", "=", "NUM", ";", "cout", "ID"]

    result = compare(a, b)
    print("Sequence A:", a)
    print("Sequence B:", b)
    print("LCS length:", result["lcs_length"])
    print("Similarity %:", result["similarity_percent"])
    print("Matched indices (a_idx, b_idx):", result["matched_indices"])