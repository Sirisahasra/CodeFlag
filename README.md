# CodeFlag — Code Plagiarism Detector

A full-stack web application that detects plagiarism between C++ source files
using token-level static analysis and dynamic programming.

## Demo

Upload two `.cpp` files → get a similarity score, highlighted matched segments,
and a risk assessment (Low / Moderate / High).

## How It Works
.cpp files uploaded
│
▼
[Preprocessor]   strips // and /* */ comments using a finite-state machine
normalizes whitespace
│
▼
[Tokenizer]      lexes source into typed tokens (KEYWORD, IDENTIFIER,
OPERATOR, NUMBER, STRING, PUNCT)
replaces all identifiers → ID, literals → NUM/STR
(makes detector robust to variable renaming)
│
▼
[LCS Engine]     builds (m+1)×(n+1) DP table — O(m·n) time
backtracks to recover matched token index pairs
│
▼
[Report Builder] maps token indices to character positions
wraps matched spans in <mark> tags for highlighting
│
▼
[Flask API]      returns JSON: similarity %, LCS length,
token counts, highlighted HTML for both files
│
▼
[React UI]       renders drag-drop upload, animated score gauge,
risk banner, side-by-side highlighted code panels
## Features

- Pairwise comparison of two `.cpp` files with highlighted token matches
- Batch comparison of N files across all N·(N-1)/2 unique pairs
- Similarity scoring via LCS (Dice coefficient formula)
- Robust to variable renaming, added comments, whitespace changes
- Risk classification: Low / Moderate / High based on score thresholds
- Line numbers in code panels, animated loading states

## Sample Results

| Pair | Similarity | Notes |
|------|-----------|-------|
| Same code, variables renamed + comments added | 100% | Normalization catches renaming |
| Dijkstra vs Bellman-Ford (same problem, different algorithm) | ~60% | Different logic, correctly lower |
| Structurally different programs | <35% | Low false positive rate |

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask, REST API |
| Frontend | React, CSS (no UI library) |
| Algorithms | Finite-state machine lexer, LCS (DP), Dice similarity |
| Testing | pytest (18 unit tests across 3 modules) |

## Project Structure
code-plagiarism-detector/
├── backend/
│   ├── app.py              # Flask entry point
│   ├── core/
│   │   ├── preprocessor.py # comment stripping (state machine)
│   │   ├── tokenizer.py    # C++ lexer + normalization
│   │   ├── similarity.py   # LCS DP + backtracking
│   │   ├── report.py       # token-to-character mapping, HTML output
│   │   └── batch.py        # N-file pairwise comparison
│   ├── api/
│   │   └── routes.py       # Flask routes
│   └── tests/              # pytest unit tests
└── frontend/
└── src/
├── App.js
└── App.css
## Setup

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
python app.py                # runs on http://127.0.0.1:5000
```

### Frontend
```bash
cd frontend
npm install
npm start                    # runs on http://localhost:3000
```

## API Reference

### POST `/api/compare`
Compares two `.cpp` files.

**Request:** `multipart/form-data` with `file1`, `file2`

**Response:**
```json
{
  "similarity_percent": 92.5,
  "lcs_length": 43,
  "token_count_file1": 48,
  "token_count_file2": 45,
  "highlighted_file1": "<html with mark tags>",
  "highlighted_file2": "<html with mark tags>"
}
```

### POST `/api/compare-multiple`
Compares N files across all unique pairs.

**Request:** `multipart/form-data` with `files` (multiple)

**Response:**
```json
{
  "file_count": 3,
  "pair_count": 3,
  "results": [
    {"file1": "a.cpp", "file2": "b.cpp", "similarity_percent": 95.0, "lcs_length": 40}
  ]
}
```

