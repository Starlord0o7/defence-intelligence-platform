import { useEffect, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [reports, setReports] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedReport, setSelectedReport] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);

  const [documents, setDocuments] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState("");
  const [uploadError, setUploadError] = useState("");

  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [asking, setAsking] = useState(false);
  const [askError, setAskError] = useState("");

  async function loadDashboard(query = "") {
    try {
      setError("");
      setLoading(true);

      const [reportsResponse, analyticsResponse] = await Promise.all([
        fetch(`${API_URL}/reports?q=${encodeURIComponent(query)}`),
        fetch(`${API_URL}/analytics`),
      ]);

      if (!reportsResponse.ok || !analyticsResponse.ok) {
        throw new Error("The backend returned an error.");
      }

      const reportsData = await reportsResponse.json();
      const analyticsData = await analyticsResponse.json();

      setReports(reportsData);
      setAnalytics(analyticsData);
    } catch {
      setError(
        "Cannot connect to the backend. Make sure FastAPI is running on port 8000."
      );
    } finally {
      setLoading(false);
    }
  }

  async function loadDocuments() {
    try {
      const response = await fetch(`${API_URL}/documents`);

      if (!response.ok) {
        throw new Error("Could not load documents.");
      }

      const data = await response.json();
      setDocuments(data.documents || []);
    } catch {
      setUploadError("Could not retrieve uploaded documents.");
    }
  }

  useEffect(() => {
    loadDashboard();
    loadDocuments();
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      loadDashboard(search);
    }, 300);

    return () => clearTimeout(timer);
  }, [search]);

  async function analyzeReport(report) {
    try {
      setSelectedReport(report);
      setAnalysis(null);
      setAnalyzing(true);

      const response = await fetch(`${API_URL}/analyze/${report.id}`, {
        method: "POST",
      });

      if (!response.ok) {
        throw new Error("Analysis request failed.");
      }

      setAnalysis(await response.json());
    } catch {
      setAnalysis({
        limitations: "Unable to run the demonstration analysis. Check the backend.",
      });
    } finally {
      setAnalyzing(false);
    }
  }

  async function uploadDocument(event) {
    event.preventDefault();

    if (!selectedFile) {
      setUploadError("Please select a PDF or TXT file first.");
      return;
    }

    setUploading(true);
    setUploadMessage("");
    setUploadError("");

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(`${API_URL}/documents/upload`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Document upload failed.");
      }

      setUploadMessage(
        `${data.filename} uploaded successfully. ${data.chunks_stored} text chunks stored.`
      );

      setSelectedFile(null);
      event.target.reset();

      await loadDocuments();
    } catch (err) {
      setUploadError(err.message || "Unable to upload document.");
    } finally {
      setUploading(false);
    }
  }

  async function askQuestion(event) {
    event.preventDefault();

    if (!question.trim()) {
      setAskError("Please enter a question.");
      return;
    }

    setAsking(true);
    setAskError("");
    setAnswer(null);

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not process your question.");
      }

      setAnswer(data);
    } catch (err) {
      setAskError(err.message || "Unable to get an answer.");
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">DI</div>
          <div>
            <h2>DEFENCE INTEL</h2>
            <span>THREAT ANALYSIS PLATFORM</span>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>
        <div className="nav-item active">▦ &nbsp; Overview</div>
        <div className="nav-item">◉ &nbsp; Intelligence Reports</div>
        <div className="nav-item">▤ &nbsp; Analytics</div>
        <div className="nav-item">⬆ &nbsp; Document Upload</div>
        <div className="nav-item">✦ &nbsp; RAG Assistant</div>

        <div className="sidebar-footer">
          <span className="status-dot" />
          Backend connection
          <strong>Local demo</strong>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <div className="breadcrumb">Workspace / Overview</div>
            <h1>Intelligence Dashboard</h1>
            <p>Monitor, analyse and review intelligence documents.</p>
          </div>
          <div className="demo-badge">DEMO ENVIRONMENT</div>
        </header>

        <section className="notice">
          <strong>Demonstration data</strong>
          <span>
            Current reports are synthetic examples, not real intelligence or
            validated threat assessments.
          </span>
        </section>

        <section className="stats">
          <div className="stat-card">
            <div className="stat-top">
              <span>Total Reports</span>
              <span className="stat-icon blue">▤</span>
            </div>
            <strong>{analytics?.total_reports ?? "—"}</strong>
            <small>Reports matching all categories</small>
          </div>

          <div className="stat-card">
            <div className="stat-top">
              <span>High Priority</span>
              <span className="stat-icon red">!</span>
            </div>
            <strong>{analytics?.high_priority ?? "—"}</strong>
            <small>Demo reports marked high</small>
          </div>

          <div className="stat-card">
            <div className="stat-top">
              <span>Medium Priority</span>
              <span className="stat-icon amber">◈</span>
            </div>
            <strong>{analytics?.medium_priority ?? "—"}</strong>
            <small>Demo reports marked medium</small>
          </div>

          <div className="stat-card">
            <div className="stat-top">
              <span>Low Priority</span>
              <span className="stat-icon green">✓</span>
            </div>
            <strong>{analytics?.low_priority ?? "—"}</strong>
            <small>Demo reports marked low</small>
          </div>
        </section>

        <section className="reports-section">
          <div className="section-heading">
            <div>
              <h2>Intelligence Reports</h2>
              <p>Search and inspect available demonstration records.</p>
            </div>
            <span className="report-count">{reports.length} results</span>
          </div>

          <div className="search-box">
            <span>⌕</span>
            <input
              type="search"
              placeholder="Search by title, category, location..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>

          {error && <div className="error">{error}</div>}

          {loading ? (
            <p className="message">Loading reports...</p>
          ) : reports.length === 0 ? (
            <p className="message">No reports match your search.</p>
          ) : (
            <div className="report-list">
              {reports.map((report) => (
                <article className="report-card" key={report.id}>
                  <div className="report-symbol">▤</div>

                  <div className="report-content">
                    <div className="report-meta">
                      <span>{report.category}</span>
                      <span>•</span>
                      <span>{report.location}</span>
                    </div>

                    <h3>{report.title}</h3>
                    <p>{report.summary}</p>
                    <small>Source: {report.source}</small>
                  </div>

                  <div className="report-actions">
                    <span
                      className={`priority ${report.priority.toLowerCase()}`}
                    >
                      {report.priority}
                    </span>
                    <button onClick={() => analyzeReport(report)}>
                      Analyse
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>

        {selectedReport && (
          <section className="analysis-panel">
            <button
              className="close-button"
              onClick={() => {
                setSelectedReport(null);
                setAnalysis(null);
              }}
            >
              Close ×
            </button>

            <h2>Demonstration Analysis</h2>
            <h3>{selectedReport.title}</h3>

            {analyzing ? (
              <p>Running demonstration analysis...</p>
            ) : analysis ? (
              <>
                <p>
                  <strong>Priority:</strong>{" "}
                  {analysis.priority ?? selectedReport.priority}
                </p>
                <p>
                  <strong>Method:</strong> {analysis.method ?? "Unavailable"}
                </p>
                <p className="analysis-limit">{analysis.limitations}</p>
              </>
            ) : null}
          </section>
        )}

        <section className="reports-section feature-section">
          <div className="section-heading">
            <div>
              <h2>Document Intelligence</h2>
              <p>Upload PDF or TXT documents for local processing.</p>
            </div>
            <span className="report-count">{documents.length} documents</span>
          </div>

          <form className="upload-form" onSubmit={uploadDocument}>
            <input
              type="file"
              accept=".pdf,.txt"
              onChange={(event) =>
                setSelectedFile(event.target.files?.[0] || null)
              }
            />

            <button type="submit" disabled={uploading}>
              {uploading ? "Processing document..." : "Upload Document"}
            </button>
          </form>

          {uploadMessage && (
            <div className="success-message">{uploadMessage}</div>
          )}

          {uploadError && <div className="error">{uploadError}</div>}

          <h3 className="subheading">Uploaded Documents</h3>

          {documents.length === 0 ? (
            <p className="message">No documents uploaded yet.</p>
          ) : (
            <div className="document-list">
              {documents.map((document) => (
                <div className="document-item" key={document.document_id}>
                  <span>▤</span>
                  <div>
                    <strong>{document.filename}</strong>
                    <small>{document.chunks_stored} chunks indexed</small>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="reports-section feature-section">
          <div className="section-heading">
            <div>
              <h2>RAG Intelligence Assistant</h2>
              <p>
                Ask questions about the content of your uploaded documents.
              </p>
            </div>
            <span className="report-count">Local AI</span>
          </div>

          <form className="ask-form" onSubmit={askQuestion}>
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Example: What military activity is described in the uploaded briefing?"
              rows={3}
            />

            <button type="submit" disabled={asking}>
              {asking ? "Generating answer..." : "Ask Question"}
            </button>
          </form>

          {askError && <div className="error">{askError}</div>}

          {answer && (
            <div className="answer-panel">
              <h3>Answer</h3>
              <p>{answer.answer}</p>

              <h3>Source References</h3>

              {answer.sources?.length > 0 ? (
                <div className="source-list">
                  {answer.sources.map((source, index) => (
                    <div
                      className="source-item"
                      key={`${source.filename}-${source.chunk_index}-${index}`}
                    >
                      <strong>{source.filename}</strong>
                      <small>
                        Page {source.page} · {source.category} ·{" "}
                        {source.date || "Date unavailable"}
                      </small>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="message">No source documents were retrieved.</p>
              )}
            </div>
          )}
        </section>

        <footer>
          Defence Intelligence & Threat Analysis Platform
          <span>Prototype v0.1.0</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
