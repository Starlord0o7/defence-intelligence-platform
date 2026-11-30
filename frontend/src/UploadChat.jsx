import { useEffect, useRef, useState } from "react";
import "./UploadChat.css";

const API_URL = "http://127.0.0.1:8000";

export default function UploadChat() {
const fileInputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState("");
  const [uploadResult, setUploadResult] = useState(null);

  const [documents, setDocuments] = useState([]);
  const [loadingDocuments, setLoadingDocuments] = useState(true);
  const [documentsError, setDocumentsError] = useState("");

  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [chatError, setChatError] = useState("");
  const [chatResult, setChatResult] = useState(null);

  async function loadDocuments() {
    setLoadingDocuments(true);
    setDocumentsError("");

    try {
      const response = await fetch(`${API_URL}/documents`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not load documents.");
      }

      setDocuments(data.documents || []);
    } catch (error) {
      setDocumentsError(error.message || "Could not load documents.");
    } finally {
      setLoadingDocuments(false);
    }
  }

  useEffect(() => {
    loadDocuments();
  }, []);

  async function uploadDocument(event) {
    event.preventDefault();
const form = event.currentTarget;
    setUploadError("");
    setUploadResult(null);

    if (!file) {
      setUploadError("Choose a PDF or TXT file first.");
      return;
    }

    const extension = file.name.toLowerCase().split(".").pop();
    if (!["pdf", "txt"].includes(extension)) {
      setUploadError("Only PDF and TXT files are supported.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setUploadError("The file must be 10 MB or smaller.");
      return;
    }

    setUploading(true);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_URL}/documents/upload`, {
        method: "POST",
        body: formData,
      });
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Document upload failed.");
      }

      setUploadResult(data);
      setFile(null);
form.reset();
      await loadDocuments();
    } catch (error) {
      setUploadError(error.message || "Document upload failed.");
    } finally {
      setUploading(false);
    }
  }

  async function askQuestion(event) {
    event.preventDefault();


    setChatError("");
    setChatResult(null);

    if (!question.trim()) {
      setChatError("Enter a question first.");
      return;
    }

    setAsking(true);

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question.trim() }),
      });
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "The question could not be answered.");
      }

      setChatResult(data);
    } catch (error) {
      setChatError(error.message || "The question could not be answered.");
    } finally {
      setAsking(false);
    }
  }

  return (
    <section className="feature-grid" aria-label="Document tools">
      <section className="feature-card">
        <h2>Upload a document</h2>
        <p className="feature-description">
          Add a PDF or TXT file to the local search database. Maximum size: 10 MB.
        </p>

        <form onSubmit={uploadDocument} className="feature-form">
          <label htmlFor="document-file">Choose a file</label>
          <input
            ref={fileInputRef}
            id="document-file"
            className="visually-hidden-file"
            type="file"
            accept=".pdf,.txt"
            onChange={(event) => setFile(event.target.files?.[0] || null)}
          />
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
          >
            Browse files
          </button>

          {file && <p className="selected-file">Selected: {file.name}</p>}

          <button type="submit" disabled={uploading}>
            {uploading ? "Uploading and indexing..." : "Upload document"}
          </button>

        </form>

        {uploadError && <p className="feature-error">{uploadError}</p>}

        {uploadResult && (
          <div className="feature-success">
            <strong>Document indexed</strong>
            <p>
              {uploadResult.filename} — {uploadResult.chunks_stored} chunk(s),
              {" "}risk priority: {uploadResult.threat_assessment?.priority}
            </p>
          </div>
        )}

        <div className="document-list">
          <h3>Indexed documents</h3>

          {loadingDocuments && <p>Loading documents...</p>}
          {documentsError && <p className="feature-error">{documentsError}</p>}
          {!loadingDocuments && !documentsError && documents.length === 0 && (
            <p>No documents indexed yet.</p>
          )}

          {!loadingDocuments && documents.length > 0 && (
            <ul>
              {documents.map((document) => (
                <li key={document.document_id}>
                  <strong>{document.filename}</strong>
                  <span>{document.chunks_stored} chunk(s)</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>

      <section className="feature-card">
        <h2>Ask the documents</h2>
        <p className="feature-description">
          Ask a question about information indexed in the local document database.
        </p>

        <form onSubmit={askQuestion} className="feature-form">
          <label htmlFor="document-question">Your question</label>
          <textarea
            id="document-question"
            rows="3"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="For example: What did the report say about transport?"
          />

          <button type="submit" disabled={asking}>
            {asking ? "Searching and asking Ollama..." : "Ask question"}
          </button>
        </form>

        {chatError && <p className="feature-error">{chatError}</p>}

        {chatResult && (
          <div className="chat-answer">
            <h3>Answer</h3>
            <p>{chatResult.answer}</p>

            {chatResult.sources?.length > 0 && (
              <div className="chat-sources">
                <strong>Sources</strong>
                <ul>
                  {chatResult.sources.map((source, index) => (
                    <li key={`${source.filename}-${source.chunk_index}-${index}`}>
                      {source.filename}, page {source.page}
                      {source.category ? ` · ${source.category}` : ""}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </section>
    </section>
  );
}