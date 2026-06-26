import { useState } from "react";
import "./App.css";

function App() {
  const [mode, setMode] = useState("pair"); // "pair" or "multi"

  // ---- Pair mode state ----
  const [file1, setFile1] = useState(null);
  const [file2, setFile2] = useState(null);
  const [pairResult, setPairResult] = useState(null);

  // ---- Multi mode state ----
  const [multiFiles, setMultiFiles] = useState([]);
  const [multiResult, setMultiResult] = useState(null);

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const getScoreColor = (score) => {
    if (score >= 80) return "#e53935";
    if (score >= 50) return "#fb8c00";
    return "#43a047";
  };

  const handlePairCompare = async () => {
    if (!file1 || !file2) {
      setError("Please select both files.");
      return;
    }
    setError("");
    setPairResult(null);
    setLoading(true);

    const formData = new FormData();
    formData.append("file1", file1);
    formData.append("file2", file2);

    try {
      const response = await fetch("http://127.0.0.1:5000/api/compare", {
        method: "POST",
        body: formData,
      });
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.error || "Something went wrong.");
      }
      const data = await response.json();
      setPairResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleMultiCompare = async () => {
    if (multiFiles.length < 2) {
      setError("Please select at least 2 files.");
      return;
    }
    setError("");
    setMultiResult(null);
    setLoading(true);

    const formData = new FormData();
    multiFiles.forEach((f) => formData.append("files", f));

    try {
      const response = await fetch(
        "http://127.0.0.1:5000/api/compare-multiple",
        {
          method: "POST",
          body: formData,
        }
      );
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.error || "Something went wrong.");
      }
      const data = await response.json();
      setMultiResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleMultiFileSelect = (e) => {
    const newFiles = Array.from(e.target.files);
    setMultiFiles((prevFiles) => {
      const existingNames = new Set(prevFiles.map((f) => f.name));
      const merged = [
        ...prevFiles,
        ...newFiles.filter((f) => !existingNames.has(f.name)),
      ];
      return merged;
    });
    // reset the input so selecting the same file again later still fires onChange
    e.target.value = "";
  };

  const removeMultiFile = (idx) => {
    setMultiFiles((prev) => prev.filter((_, i) => i !== idx));
  };

  const switchMode = (newMode) => {
    setMode(newMode);
    setError("");
    setPairResult(null);
    setMultiResult(null);
  };

  return (
    <div className="page">
      <header className="header">
        <h1>Code Plagiarism Detector</h1>
        <p className="subtitle">
          Token-level C++ similarity analysis using LCS
        </p>
      </header>

      <div className="tabs">
        <button
          className={mode === "pair" ? "tab active" : "tab"}
          onClick={() => switchMode("pair")}
        >
          Compare 2 Files
        </button>
        <button
          className={mode === "multi" ? "tab active" : "tab"}
          onClick={() => switchMode("multi")}
        >
          Compare Multiple Files
        </button>
      </div>

      {mode === "pair" && (
        <>
          <div className="upload-grid">
            <div className="upload-card">
              <span className="upload-label">File 1</span>
              <input
                type="file"
                accept=".cpp"
                onChange={(e) => setFile1(e.target.files[0])}
              />
              {file1 && <span className="filename">{file1.name}</span>}
            </div>

            <div className="upload-card">
              <span className="upload-label">File 2</span>
              <input
                type="file"
                accept=".cpp"
                onChange={(e) => setFile2(e.target.files[0])}
              />
              {file2 && <span className="filename">{file2.name}</span>}
            </div>
          </div>

          <div className="action-row">
            <button onClick={handlePairCompare} disabled={loading}>
              {loading ? "Analyzing..." : "Compare Files"}
            </button>
          </div>
        </>
      )}

      {mode === "multi" && (
        <>
          <div className="upload-card multi-card">
            <span className="upload-label">
              Select multiple .cpp files (2 or more). You can open the
              picker more than once — files will accumulate below.
            </span>
            <input
              type="file"
              accept=".cpp"
              multiple
              onChange={handleMultiFileSelect}
            />

            {multiFiles.length > 0 && (
              <>
                <ul className="file-list">
                  {multiFiles.map((f, idx) => (
                    <li key={f.name + idx}>
                      <span>{f.name}</span>
                      <button
                        className="remove-file-btn"
                        onClick={() => removeMultiFile(idx)}
                      >
                        ✕
                      </button>
                    </li>
                  ))}
                </ul>
                <button
                  className="clear-files-btn"
                  onClick={() => setMultiFiles([])}
                >
                  Clear all
                </button>
              </>
            )}
          </div>

          <div className="action-row">
            <button onClick={handleMultiCompare} disabled={loading}>
              {loading ? "Analyzing..." : "Compare All Pairs"}
            </button>
          </div>
        </>
      )}

      {error && <p className="error">{error}</p>}
      {loading && <div className="skeleton">Running tokenizer + LCS...</div>}

      {mode === "pair" && pairResult && (
        <>
          <div className="score-section">
            <div
              className="score-circle"
              style={{
                background: `conic-gradient(${getScoreColor(
                  pairResult.similarity_percent
                )} ${pairResult.similarity_percent * 3.6}deg, #2a2a2a 0deg)`,
              }}
            >
              <div className="score-inner">
                <span className="score-value">
                  {pairResult.similarity_percent}%
                </span>
                <span className="score-text">similarity</span>
              </div>
            </div>

            <div className="stats">
              <div className="stat">
                <span className="stat-label">LCS Length</span>
                <span className="stat-value">{pairResult.lcs_length}</span>
              </div>
              <div className="stat">
                <span className="stat-label">Tokens (File 1)</span>
                <span className="stat-value">
                  {pairResult.token_count_file1}
                </span>
              </div>
              <div className="stat">
                <span className="stat-label">Tokens (File 2)</span>
                <span className="stat-value">
                  {pairResult.token_count_file2}
                </span>
              </div>
            </div>
          </div>

          <div className="code-grid">
            <div className="code-panel">
              <div className="code-panel-header">{pairResult.file1_name}</div>
              <pre
                className="code-block"
                dangerouslySetInnerHTML={{
                  __html: pairResult.highlighted_file1,
                }}
              />
            </div>

            <div className="code-panel">
              <div className="code-panel-header">{pairResult.file2_name}</div>
              <pre
                className="code-block"
                dangerouslySetInnerHTML={{
                  __html: pairResult.highlighted_file2,
                }}
              />
            </div>
          </div>
        </>
      )}

      {mode === "multi" && multiResult && (
        <div className="results-table-wrapper">
          <p className="result-summary">
            Compared {multiResult.file_count} files across{" "}
            {multiResult.pair_count} pairs, sorted by similarity:
          </p>
          <table className="results-table">
            <thead>
              <tr>
                <th>File 1</th>
                <th>File 2</th>
                <th>Similarity</th>
                <th>LCS Length</th>
              </tr>
            </thead>
            <tbody>
              {multiResult.results.map((row, idx) => (
                <tr key={idx}>
                  <td>{row.file1}</td>
                  <td>{row.file2}</td>
                  <td>
                    <span
                      className="badge"
                      style={{
                        background: getScoreColor(row.similarity_percent),
                      }}
                    >
                      {row.similarity_percent}%
                    </span>
                  </td>
                  <td>{row.lcs_length}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default App;