"""
api/routes.py

Defines the REST API endpoints for the plagiarism detector.
"""

from flask import Blueprint, request, jsonify

from core.preprocessor import preprocess
from core.tokenizer import tokenize, normalize_tokens
from core.similarity import compare
from core.report import tokenize_with_positions, build_highlighted_html
from core.batch import compare_all_pairs

api_bp = Blueprint("api", __name__)


def read_uploaded_file(file_storage):
    raw_bytes = file_storage.read()
    return raw_bytes.decode("utf-8", errors="ignore")


@api_bp.route("/api/compare", methods=["POST"])
def compare_files():
    if "file1" not in request.files or "file2" not in request.files:
        return jsonify({"error": "Both file1 and file2 are required."}), 400

    file1 = request.files["file1"]
    file2 = request.files["file2"]

    if file1.filename == "" or file2.filename == "":
        return jsonify({"error": "One or both files are empty/unselected."}), 400

    source1 = read_uploaded_file(file1)
    source2 = read_uploaded_file(file2)

    clean1 = preprocess(source1)
    clean2 = preprocess(source2)

    raw_tokens1 = tokenize(clean1)
    raw_tokens2 = tokenize(clean2)

    norm_tokens1 = normalize_tokens(raw_tokens1)
    norm_tokens2 = normalize_tokens(raw_tokens2)

    result = compare(norm_tokens1, norm_tokens2)

    matched_indices_a = {pair[0] for pair in result["matched_indices"]}
    matched_indices_b = {pair[1] for pair in result["matched_indices"]}

    positioned_tokens1 = tokenize_with_positions(clean1)
    positioned_tokens2 = tokenize_with_positions(clean2)

    highlighted_html1 = build_highlighted_html(clean1, positioned_tokens1, matched_indices_a)
    highlighted_html2 = build_highlighted_html(clean2, positioned_tokens2, matched_indices_b)

    response = {
        "file1_name": file1.filename,
        "file2_name": file2.filename,
        "similarity_percent": result["similarity_percent"],
        "lcs_length": result["lcs_length"],
        "token_count_file1": len(norm_tokens1),
        "token_count_file2": len(norm_tokens2),
        "highlighted_file1": highlighted_html1,
        "highlighted_file2": highlighted_html2,
    }

    return jsonify(response), 200


@api_bp.route("/api/compare-multiple", methods=["POST"])
def compare_multiple_files():
    uploaded_files = request.files.getlist("files")

    if len(uploaded_files) < 2:
        return jsonify({"error": "Upload at least 2 files."}), 400

    files = []
    for f in uploaded_files:
        if f.filename == "":
            continue
        content = read_uploaded_file(f)
        files.append((f.filename, content))

    if len(files) < 2:
        return jsonify({"error": "At least 2 valid files are required."}), 400

    results = compare_all_pairs(files)

    return jsonify({
        "file_count": len(files),
        "pair_count": len(results),
        "results": results,
    }), 200