import { useEffect, useMemo, useState } from "react";
import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

const NAV_ITEMS = [
  { id: "overview", icon: "▦", label: "Overview" },
  { id: "ucdp", icon: "◎", label: "UCDP India Events" },
  { id: "reports", icon: "◉", label: "Intelligence Reports" },
  { id: "analytics", icon: "▤", label: "Analytics" },
  { id: "documents", icon: "⬆", label: "Document Upload" },
  { id: "rag", icon: "✦", label: "RAG Assistant" },
];

function formatNumber(value) {
  return Number(value || 0).toLocaleString("en-IN");
}

function formatDate(value) {
  if (!value) return "Date unavailable";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? String(value) : date.toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric", timeZone: "UTC" });
}

function MapResize() {
  const map = useMap();
  useEffect(() => {
    const timer = setTimeout(() => map.invalidateSize(), 150);
    return () => clearTimeout(timer);
  }, [map]);
  return null;
}

function StatCard({ label, value, note, icon, tone = "blue" }) {
  return (
    <div className="stat-card">
      <div className="stat-top"><span>{label}</span><span className={`stat-icon ${tone}`}>{icon}</span></div>
      <strong>{value ?? "—"}</strong>
      <small>{note}</small>
    </div>
  );
}

function YearChart({ counts = {} }) {
  const entries = Object.entries(counts).sort((a, b) => Number(a[0]) - Number(b[0])).slice(-15);
  const max = Math.max(1, ...entries.map(([, count]) => Number(count)));
  if (!entries.length) return <p className="message">Yearly data is not available.</p>;
  return (
    <div className="year-chart" aria-label="Yearly recorded events bar chart">
      {entries.map(([year, count]) => (
        <div className="year-bar-wrap" key={year} title={`${year}: ${formatNumber(count)} events`}>
          <span className="year-value">{formatNumber(count)}</span>
          <div className="year-bar-track"><div className="year-bar" style={{ height: `${Math.max(3, (Number(count) / max) * 100)}%` }} /></div>
          <span className="year-label">{year.slice(-2)}</span>
        </div>
      ))}
    </div>
  );
}

function StateBars({ states = {} }) {
  const entries = Object.entries(states).sort((a, b) => Number(b[1]) - Number(a[1])).slice(0, 10);
  const max = Math.max(1, ...entries.map(([, count]) => Number(count)));
  if (!entries.length) return <p className="message">State/region data is not available.</p>;
  return (
    <div className="state-bars">
      {entries.map(([state, count]) => (
        <div className="state-bar-row" key={state}>
          <span title={state}>{state}</span>
          <div className="state-track"><div className="state-fill" style={{ width: `${(Number(count) / max) * 100}%` }} /></div>
          <strong>{formatNumber(count)}</strong>
        </div>
      ))}
    </div>
  );
}

function EventMap({ events }) {
  const mapped = events.filter((event) => Number.isFinite(Number(event.latitude)) && Number.isFinite(Number(event.longitude)) && Number(event.latitude) !== 0 && Number(event.longitude) !== 0);
  return (
    <div className="map-shell">
      <MapContainer center={[22.5, 82.5]} zoom={4} scrollWheelZoom className="event-map">
        <MapResize />
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {mapped.map((event) => (
          <CircleMarker
            key={event.id ?? `${event.relid}-${event.date_start}`}
            center={[Number(event.latitude), Number(event.longitude)]}
            radius={Math.min(9, Math.max(4, Math.sqrt(Number(event.best || 1))))}
            pathOptions={{ color: "#ff8b75", fillColor: "#ff654d", fillOpacity: 0.72, weight: 1 }}
          >
            <Popup>
              <div className="map-popup">
                <strong>{event.where_description || event.adm_1 || "Recorded event"}</strong>
                <span>{formatDate(event.date_start)}</span>
                <span>{event.violence_type_label || "Violence type unavailable"}</span>
                <span>{event.side_a || "Actor unavailable"} vs {event.side_b || "Actor unavailable"}</span>
                <span>Best estimate fatalities: {formatNumber(event.best)}</span>
              </div>
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
      <div className="map-caption">Showing up to {formatNumber(mapped.length)} geolocated records from the current event query. Marker size is indicative of the event-level best fatality estimate.</div>
    </div>
  );
}

function App() {
  const [activeView, setActiveView] = useState("overview");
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

  const [ucdpSummary, setUcdpSummary] = useState(null);
  const [ucdpEvents, setUcdpEvents] = useState([]);
  const [ucdpTotal, setUcdpTotal] = useState(0);
  const [ucdpStates, setUcdpStates] = useState([]);
  const [ucdpYears, setUcdpYears] = useState([]);
  const [ucdpCategories, setUcdpCategories] = useState([]);
  const [ucdpState, setUcdpState] = useState("");
  const [ucdpCategory, setUcdpCategory] = useState("");
  const [ucdpYear, setUcdpYear] = useState("");
  const [ucdpSearch, setUcdpSearch] = useState("");
  const [ucdpLoading, setUcdpLoading] = useState(false);
  const [ucdpError, setUcdpError] = useState("");

  async function loadDashboard(query = "") {
    try {
      setError("");
      setLoading(true);
      const [reportsResponse, analyticsResponse] = await Promise.all([
        fetch(`${API_URL}/reports?q=${encodeURIComponent(query)}`),
        fetch(`${API_URL}/analytics`),
      ]);
      if (!reportsResponse.ok || !analyticsResponse.ok) throw new Error("The backend returned an error.");
      setReports(await reportsResponse.json());
      setAnalytics(await analyticsResponse.json());
    } catch {
      setError("Cannot connect to the backend. Make sure FastAPI is running on port 8000.");
    } finally {
      setLoading(false);
    }
  }

  async function loadDocuments() {
    try {
      const response = await fetch(`${API_URL}/documents`);
      if (!response.ok) throw new Error("Could not load documents.");
      const data = await response.json();
      setDocuments(data.documents || []);
    } catch {
      setUploadError("Could not retrieve uploaded documents.");
    }
  }

  async function loadUcdpFiltersAndSummary() {
    try {
      const [summaryRes, statesRes, yearsRes, categoriesRes] = await Promise.all([
        fetch(`${API_URL}/ucdp/summary`),
        fetch(`${API_URL}/ucdp/states`),
        fetch(`${API_URL}/ucdp/years`),
        fetch(`${API_URL}/ucdp/categories`),
      ]);
      if (![summaryRes, statesRes, yearsRes, categoriesRes].every((response) => response.ok)) throw new Error("One or more UCDP endpoints returned an error.");
      const [summary, states, years, categories] = await Promise.all([
        summaryRes.json(), statesRes.json(), yearsRes.json(), categoriesRes.json(),
      ]);
      setUcdpSummary(summary);
      setUcdpStates(states.states || []);
      setUcdpYears(years.years || []);
      setUcdpCategories(categories.categories || []);
    } catch (err) {
      setUcdpError(err.message || "Could not load UCDP summary and filters.");
    }
  }

  async function loadUcdpEvents() {
    setUcdpLoading(true);
    setUcdpError("");
    try {
      const params = new URLSearchParams({ limit: "500", offset: "0" });
      if (ucdpState) params.set("state", ucdpState);
      if (ucdpCategory) params.set("category", ucdpCategory);
      if (ucdpYear) params.set("year", ucdpYear);
      if (ucdpSearch.trim()) params.set("search", ucdpSearch.trim());
      const response = await fetch(`${API_URL}/ucdp/events?${params.toString()}`);
      if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(body.detail || "Could not load UCDP events.");
      }
      const data = await response.json();
      setUcdpEvents(data.events || []);
      setUcdpTotal(data.total || 0);
    } catch (err) {
      setUcdpError(err.message || "Unable to load UCDP events.");
    } finally {
      setUcdpLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
    loadDocuments();
    loadUcdpFiltersAndSummary();
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => loadDashboard(search), 300);
    return () => clearTimeout(timer);
  }, [search]);

  useEffect(() => {
    const timer = setTimeout(() => loadUcdpEvents(), 250);
    return () => clearTimeout(timer);
  }, [ucdpState, ucdpCategory, ucdpYear, ucdpSearch]);

  async function analyzeReport(report) {
    try {
      setSelectedReport(report);
      setAnalysis(null);
      setAnalyzing(true);
      const response = await fetch(`${API_URL}/analyze/${report.id}`, { method: "POST" });
      if (!response.ok) throw new Error("Analysis request failed.");
      setAnalysis(await response.json());
    } catch {
      setAnalysis({ limitations: "Unable to run the demonstration analysis. Check the backend." });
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
      const response = await fetch(`${API_URL}/documents/upload`, { method: "POST", body: formData });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Document upload failed.");
      setUploadMessage(`${data.filename} uploaded successfully. ${data.chunks_stored} text chunks stored.`);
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
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not process your question.");
      setAnswer(data);
    } catch (err) {
      setAskError(err.message || "Unable to get an answer.");
    } finally {
      setAsking(false);
    }
  }

  const categoryCounts = ucdpSummary?.violence_category_counts || {};
  const activeTitle = NAV_ITEMS.find((item) => item.id === activeView)?.label || "Overview";
  const visibleRecentEvents = useMemo(() => ucdpEvents.slice(0, 12), [ucdpEvents]);

  function renderUcdpDashboard() {
    return (
      <>
        <section className="notice ucdp-notice">
          <strong>Historical public dataset · UCDP GED {ucdpSummary?.version || "v26.1"}</strong>
          <span>Recorded organised-violence events in India. This is historical research data, not live intelligence, military deployment data, or a validated threat assessment.</span>
        </section>
        {ucdpError && <div className="error">{ucdpError}</div>}
        <section className="stats">
          <StatCard label="India event records" value={formatNumber(ucdpSummary?.total_records)} note="Records in processed India subset" icon="◎" tone="blue" />
          <StatCard label="State-based conflict" value={formatNumber(categoryCounts["State-based conflict"])} note="UCDP violence category 1" icon="▤" tone="red" />
          <StatCard label="One-sided violence" value={formatNumber(categoryCounts["One-sided violence"])} note="UCDP violence category 3" icon="◈" tone="amber" />
          <StatCard label="Non-state conflict" value={formatNumber(categoryCounts["Non-state conflict"])} note="UCDP violence category 2" icon="✓" tone="green" />
        </section>
        <section className="reports-section feature-section">
          <div className="section-heading"><div><h2>India Event Explorer</h2><p>Filter recorded events by state/region, event category, year or keyword.</p></div><span className="report-count">{formatNumber(ucdpTotal)} matching records</span></div>
          <div className="ucdp-filters">
            <label>State / region<select value={ucdpState} onChange={(event) => setUcdpState(event.target.value)}><option value="">All states / regions</option>{ucdpStates.map((state) => <option key={state} value={state}>{state}</option>)}</select></label>
            <label>Violence category<select value={ucdpCategory} onChange={(event) => setUcdpCategory(event.target.value)}><option value="">All categories</option>{ucdpCategories.map((category) => <option key={category} value={category}>{category}</option>)}</select></label>
            <label>Year<select value={ucdpYear} onChange={(event) => setUcdpYear(event.target.value)}><option value="">All years</option>{ucdpYears.map((year) => <option key={year} value={year}>{year}</option>)}</select></label>
            <label className="filter-search">Search<input type="search" value={ucdpSearch} onChange={(event) => setUcdpSearch(event.target.value)} placeholder="Actor, conflict, district..." /></label>
          </div>
          {ucdpLoading ? <p className="message">Loading event records and map points...</p> : <EventMap events={ucdpEvents} />}
          <p className="data-note">The map displays up to 500 matching records per query. Use filters to narrow the results. Events without valid coordinates are not plotted.</p>
        </section>
        <div className="content-grid">
          <section className="reports-section feature-section"><div className="section-heading"><div><h2>Events by year</h2><p>Last 15 years in the processed dataset</p></div></div><YearChart counts={ucdpSummary?.yearly_event_counts} /></section>
          <section className="reports-section feature-section"><div className="section-heading"><div><h2>Top affected regions</h2><p>Event record counts by source region label</p></div></div><StateBars states={ucdpSummary?.top_15_states_or_regions} /></section>
        </div>
        <section className="reports-section feature-section">
          <div className="section-heading"><div><h2>Recent recorded events</h2><p>Latest matching records returned by the API</p></div><span className="report-count">{visibleRecentEvents.length} shown</span></div>
          {ucdpLoading ? <p className="message">Loading events...</p> : visibleRecentEvents.length === 0 ? <p className="message">No events match these filters.</p> : (
            <div className="table-scroll"><table className="event-table"><thead><tr><th>Date</th><th>State / region</th><th>Event category</th><th>Actors</th><th>Best estimate</th></tr></thead><tbody>
              {visibleRecentEvents.map((event) => <tr key={event.id ?? event.relid}><td>{formatDate(event.date_start)}</td><td>{event.adm_1 || "Not specified"}</td><td>{event.violence_type_label || "Not specified"}</td><td>{event.side_a || "Unknown"} <span className="versus">vs</span> {event.side_b || "Unknown"}</td><td>{formatNumber(event.best)}</td></tr>)}
            </tbody></table></div>
          )}
        </section>
        <section className="attribution-panel"><strong>Dataset attribution and limitations</strong><p>{ucdpSummary?.attribution || "Uppsala Conflict Data Program (UCDP), Georeferenced Event Dataset."} Licensed under CC BY 4.0; retain attribution when redistributing or presenting this dataset.</p><p>Coverage: {ucdpSummary?.earliest_event_date || "1989"} to {ucdpSummary?.latest_event_date || "2025"}. Fatality figures are event-level dataset estimates and should not be interpreted as unique-person counts. Historical state/region labels may contain spelling variants.</p></section>
      </>
    );
  }

  function renderReports() {
    return (
      <section className="reports-section">
        <div className="section-heading"><div><h2>Intelligence Reports</h2><p>Search and inspect available demonstration records.</p></div><span className="report-count">{reports.length} results</span></div>
        <div className="search-box"><span>⌕</span><input type="search" placeholder="Search by title, category, location..." value={search} onChange={(event) => setSearch(event.target.value)} /></div>
        {error && <div className="error">{error}</div>}
        {loading ? <p className="message">Loading reports...</p> : reports.length === 0 ? <p className="message">No reports match your search.</p> : (
          <div className="report-list">{reports.map((report) => <article className="report-card" key={report.id}><div className="report-symbol">▤</div><div className="report-content"><div className="report-meta"><span>{report.category}</span><span>•</span><span>{report.location}</span></div><h3>{report.title}</h3><p>{report.summary}</p><small>Source: {report.source}</small></div><div className="report-actions"><span className={`priority ${(report.priority || "low").toLowerCase()}`}>{report.priority}</span><button onClick={() => analyzeReport(report)}>Analyse</button></div></article>)}</div>
        )}
        {selectedReport && <section className="analysis-panel"><button className="close-button" onClick={() => { setSelectedReport(null); setAnalysis(null); }}>Close ×</button><h2>Demonstration Analysis</h2><h3>{selectedReport.title}</h3>{analyzing ? <p>Running demonstration analysis...</p> : analysis ? <><p><strong>Priority:</strong> {analysis.priority ?? selectedReport.priority}</p><p><strong>Method:</strong> {analysis.method ?? "Unavailable"}</p><p className="analysis-limit">{analysis.limitations}</p></> : null}</section>}
      </section>
    );
  }

  function renderDocuments() {
    return <section className="reports-section"><div className="section-heading"><div><h2>Document Intelligence</h2><p>Upload PDF or TXT documents for local processing and indexing.</p></div><span className="report-count">{documents.length} documents</span></div><form className="upload-form" onSubmit={uploadDocument}><input type="file" accept=".pdf,.txt" onChange={(event) => setSelectedFile(event.target.files?.[0] || null)} /><button type="submit" disabled={uploading}>{uploading ? "Processing document..." : "Upload Document"}</button></form>{uploadMessage && <div className="success-message">{uploadMessage}</div>}{uploadError && <div className="error">{uploadError}</div>}<h3 className="subheading">Uploaded Documents</h3>{documents.length === 0 ? <p className="message">No documents uploaded yet.</p> : <div className="document-list">{documents.map((document) => <div className="document-item" key={document.document_id}><span>▤</span><div><strong>{document.filename}</strong><small>{document.chunks_stored} chunks indexed</small></div></div>)}</div>}</section>;
  }

  function renderRag() {
    return <section className="reports-section"><div className="section-heading"><div><h2>RAG Intelligence Assistant</h2><p>Ask questions about the content of your uploaded documents.</p></div><span className="report-count">Local AI</span></div><form className="ask-form" onSubmit={askQuestion}><textarea value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Example: What military activity is described in the uploaded briefing?" rows={3} /><button type="submit" disabled={asking}>{asking ? "Generating answer..." : "Ask Question"}</button></form>{askError && <div className="error">{askError}</div>}{answer && <div className="answer-panel"><h3>Answer</h3><p>{answer.answer}</p><h3>Source References</h3>{answer.sources?.length > 0 ? <div className="source-list">{answer.sources.map((source, index) => <div className="source-item" key={`${source.filename}-${source.chunk_index}-${index}`}><strong>{source.filename}</strong><small>Page {source.page} · {source.category} · {source.date || "Date unavailable"}</small></div>)}</div> : <p className="message">No source documents were retrieved.</p>}</div>}</section>;
  }

  function renderOverview() {
    return <>
      <section className="notice"><strong>Demonstration data</strong><span>Report cards below are synthetic examples, not real intelligence or validated threat assessments. Historical UCDP records are shown separately.</span></section>
      <section className="stats"><StatCard label="Total Reports" value={analytics?.total_reports ?? "—"} note="Synthetic demonstration reports" icon="▤" tone="blue" /><StatCard label="High Priority" value={analytics?.high_priority ?? "—"} note="Demo reports marked high" icon="!" tone="red" /><StatCard label="Medium Priority" value={analytics?.medium_priority ?? "—"} note="Demo reports marked medium" icon="◈" tone="amber" /><StatCard label="Low Priority" value={analytics?.low_priority ?? "—"} note="Demo reports marked low" icon="✓" tone="green" /></section>
      <section className="reports-section"><div className="section-heading"><div><h2>Platform modules</h2><p>Open a module from the sidebar to explore its functionality.</p></div></div><div className="module-grid">{NAV_ITEMS.filter((item) => item.id !== "overview").map((item) => <button className="module-card" key={item.id} onClick={() => setActiveView(item.id)}><span>{item.icon}</span><strong>{item.label}</strong><small>Open module →</small></button>)}</div></section>
      <section className="reports-section feature-section"><div className="section-heading"><div><h2>Recent demonstration reports</h2><p>Latest synthetic report examples from the backend.</p></div><button className="text-button" onClick={() => setActiveView("reports")}>View all reports →</button></div>{loading ? <p className="message">Loading reports...</p> : reports.slice(0, 3).map((report) => <article className="report-card" key={report.id}><div className="report-symbol">▤</div><div className="report-content"><div className="report-meta"><span>{report.category}</span><span>•</span><span>{report.location}</span></div><h3>{report.title}</h3><p>{report.summary}</p></div><div className="report-actions"><span className={`priority ${(report.priority || "low").toLowerCase()}`}>{report.priority}</span><button onClick={() => { setActiveView("reports"); analyzeReport(report); }}>Analyse</button></div></article>)}</section>
    </>;
  }

  function renderAnalytics() {
    return <><section className="notice"><strong>Analytics scope</strong><span>Report priority statistics below describe the synthetic demo reports. UCDP historical event analytics are available in the UCDP India Events section.</span></section><section className="stats"><StatCard label="Total demo reports" value={analytics?.total_reports ?? "—"} note="Synthetic reports" icon="▤" /><StatCard label="High priority" value={analytics?.high_priority ?? "—"} note="Rule-assigned demo priority" icon="!" tone="red" /><StatCard label="Medium priority" value={analytics?.medium_priority ?? "—"} note="Rule-assigned demo priority" icon="◈" tone="amber" /><StatCard label="Low priority" value={analytics?.low_priority ?? "—"} note="Rule-assigned demo priority" icon="✓" tone="green" /></section><section className="reports-section feature-section"><div className="section-heading"><div><h2>Historical UCDP dataset</h2><p>India recorded event coverage in UCDP GED.</p></div><button className="text-button" onClick={() => setActiveView("ucdp")}>Open UCDP analytics →</button></div><div className="stats ucdp-mini-stats"><StatCard label="UCDP event records" value={formatNumber(ucdpSummary?.total_records)} note="India subset" icon="◎" /><StatCard label="First event date" value={ucdpSummary?.earliest_event_date || "—"} note="Historical coverage start" icon="◷" /><StatCard label="Latest event date" value={ucdpSummary?.latest_event_date || "—"} note="Not live data" icon="◷" /></div></section></>;
  }

  let pageContent;
  if (activeView === "overview") pageContent = renderOverview();
  else if (activeView === "ucdp") pageContent = renderUcdpDashboard();
  else if (activeView === "reports") pageContent = renderReports();
  else if (activeView === "analytics") pageContent = renderAnalytics();
  else if (activeView === "documents") pageContent = renderDocuments();
  else if (activeView === "rag") pageContent = renderRag();

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand"><div className="brand-icon">DI</div><div><h2>DEFENCE INTEL</h2><span>THREAT ANALYSIS PLATFORM</span></div></div>
        <div className="nav-label">WORKSPACE</div>
        <nav className="nav-menu" aria-label="Main navigation">{NAV_ITEMS.map((item) => <button key={item.id} className={`nav-item ${activeView === item.id ? "active" : ""}`} onClick={() => setActiveView(item.id)}><span className="nav-icon">{item.icon}</span>{item.label}</button>)}</nav>
        <div className="sidebar-footer"><span className="status-dot" />Backend connection<strong>Local demo</strong></div>
      </aside>
      <main className="main">
        <header className="topbar"><div><div className="breadcrumb">Workspace / {activeTitle}</div><h1>{activeTitle === "Overview" ? "Intelligence Dashboard" : activeTitle}</h1><p>Monitor, analyse and review public historical data and intelligence documents.</p></div><div className="demo-badge">LOCAL DEMO ENVIRONMENT</div></header>
        {pageContent}
        <footer>Defence Intelligence &amp; Threat Analysis Platform <span>Prototype v0.2.0</span></footer>
      </main>
    </div>
  );
}

export default App;
