**# Frontend Testing Report**



**\*\*Project:\*\* AI-Powered Defence Intelligence \& Threat Analysis Platform**

**\*\*Date:\*\* 2026-12-02**

**\*\*Branch:\*\* `sneha/frontend-validation`**

**\*\*Base commit:\*\* `6d53e93` (`origin/main`)**



**## Summary**



**The frontend build succeeded. Overview, Intelligence Reports, document upload, and RAG question answering worked in the local test environment. The UCDP India Events section did not load its data because the live backend returned 404 responses for its UCDP API routes. Analytics report totals worked, but its historical UCDP summary was empty for the same reason. A narrow-window check also found horizontal overflow in the navigation.**



**\*\*Overall result: Partial pass.\*\* Core report and document/RAG flows worked; UCDP data and narrow-screen layout need follow-up.**



**## Testing Methodology**



**- Checked out the latest fetched `origin/main` commit `6d53e93` on the separate branch `sneha/frontend-validation`.**

**- Installed frontend packages with `npm ci` and built with `npm run build`.**

**- Started FastAPI at `http://127.0.0.1:8000` and Vite at port `5173`.**

**- Opened the frontend at `http://localhost:5173` to match the backendâ€™s configured CORS origin.**

**- Checked `/health`, `/reports`, `/analytics`, and the live `/openapi.json` route list.**

**- Manually navigated each of the six dashboard sections and exercised report search, report analysis, document upload, and RAG question answering.**

**- Inspected the browser Console after clearing it and reloading the page.**

**- Checked the layout at a narrower window width.**



**## Environment and Build**



**- Windows local development environment**

**- Python 3.13 virtual environment**

**- Node.js `v24.19.0`**

**- npm `11.17.0`**

**- Frontend `npm ci`: completed; 0 vulnerabilities reported**

**- Frontend `npm run build`: succeeded with Vite `8.3.5`**

**- Backend `pip check`: â€œNo broken requirements foundâ€**

**- Backend dependency imports: succeeded; PyMuPDF emitted a non-blocking `fitz` deprecation warning**

**- `GET /health`: returned `{"status":"healthy"}`**

**- `GET /reports`: returned 3 synthetic reports**

**- `GET /analytics`: returned 3 total reports, with 1 high, 1 medium, and 1 low priority**



**## Section-by-Section Results**



**| Section | Result | Findings |**

**|---|---|---|**

**| Overview | \*\*PASS\*\* | Loaded 3 synthetic reports and priority totals of 1 high, 1 medium, and 1 low. |**

**| UCDP India Events | \*\*FAIL\*\* | The page shell, filters, and map rendered, but the page showed â€œNot Foundâ€ and 0 matching records. The browser received 404 responses for `/ucdp/summary`, `/ucdp/years`, `/ucdp/states`, `/ucdp/categories`, and `/ucdp/events`. |**

**| Intelligence Reports | \*\*PASS\*\* | Three synthetic reports displayed. Searching â€œSevere Weatherâ€ narrowed results to â€œSevere Weather Disrupts Transport.â€ The Analyse button opened a result showing High priority, keyword-based scoring, and the synthetic-data limitation notice. No numeric score was visible in the displayed analysis panel. |**

**| Analytics | \*\*PARTIAL\*\* | Synthetic report totals and priority counts were correct. Historical UCDP cards showed 0 or dashes because the UCDP API routes returned 404. |**

**| Document Upload | \*\*PASS\*\* | Uploaded `test\_report.txt` from `backend/sample\_documents`. The UI reported successful upload and 1 text chunk stored. The document page showed the indexed-document list. |**

**| RAG Assistant | \*\*PASS\*\* | Asked what disrupted transportation and what emergency services advised. The answer matched the test report and cited `test\_report.txt` as a source. |**



**## Navigation, States, Errors, and Responsiveness**



**- All six navigation sections could be opened.**

**- Report search, Analyse, file selection/upload, and RAG question submission worked.**

**- Upload and RAG returned successful results; no persistent loading state was observed.**

**- The UCDP page displayed a â€œNot Foundâ€ error when its API requests failed.**

**- Initial CORS errors disappeared after opening the cloned frontend at `http://localhost:5173`. The remaining Console errors after reload were UCDP 404s.**

**- The React DevTools download message was informational, not an application error.**

**- At a narrower window width, the navigation became horizontally scrollable and some items were off-screen. This is a responsive-layout issue.**



**## Issues Found and Fixes**



**### 1. Frontend CORS errors â€” resolved for local testing**



**The frontend was first opened at `http://127.0.0.1:5175`, but the backend allows `http://localhost:5173` and `http://localhost:5174`. Because the origins differed, the browser blocked frontend API requests.**



**\*\*Resolution used:\*\* stopped the older Vite servers, ran the cloned frontend on port `5173`, and opened it using `http://localhost:5173`. No source-code change was made for this issue.**



**### 2. UCDP API routes return 404 â€” unresolved**



**The frontend requests five `/ucdp/...` routes. The backend source contains `backend/ucdp\_routes.py` with those route definitions and `backend/main.py` contains an `app.include\_router(ucdp\_router)` call. However, the live backendâ€™s OpenAPI route list did not include any `/ucdp/...` routes, and requests returned 404.**



**\*\*Recommended follow-up:\*\* investigate why the UCDP router is not registered in the running FastAPI app. Verify the routes appear in `/openapi.json` and return successful responses before marking UCDP or historical UCDP analytics as passing.**



**### 3. Narrow-screen navigation overflow â€” unresolved**



**At a narrower viewport, the navigation displayed a horizontal scrollbar and some menu items were off-screen.**



**\*\*Recommended follow-up:\*\* review the responsive navigation styles and retest at mobile and tablet widths.**



**## Screenshots**



**Screenshots are stored in `docs/screenshots/frontend-testing/`.**



**- \[Overview](screenshots/frontend-testing/overview.png)**

**- \[UCDP India Events error](screenshots/frontend-testing/ucdp-events.png)**

**- \[Intelligence Reports and analysis](screenshots/frontend-testing/intelligence-reports.png)**

**- \[Analytics](screenshots/frontend-testing/analytics.png)**

**- \[Historical UCDP analytics cards](screenshots/frontend-testing/analytics-ucdp-summary.png)**

**- \[Document Upload](screenshots/frontend-testing/document-upload.png)**

**- \[RAG Assistant answer and source](screenshots/frontend-testing/rag-assistant.png)**

**- \[Narrow navigation layout](screenshots/frontend-testing/narrow-navigation.png)**



**## Conclusion**



**The local frontend build, synthetic report flows, document upload, and RAG question answering were verified successfully. The frontend and backend communicate when the frontend is opened from an allowed CORS origin. The project is \*\*not a complete pass\*\* because UCDP API routes remain unavailable in the live backend and the narrow-screen navigation overflows. These issues should be resolved and retested before claiming all six sections work.**
