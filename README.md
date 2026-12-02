# AI-Powered Defence Intelligence & Threat Analysis Platform

A student major project developed using React, FastAPI, local AI models, document-based Retrieval-Augmented Generation (RAG), and historical conflict-event data.

## Features

- Dashboard with project overview and demonstration reports.
- Historical UCDP India conflict-event analytics.
- Interactive map, filters, charts, and event tables.
- PDF and TXT document upload and processing.
- Local RAG assistant with document-based answers and source references.
- Local language-model inference using Ollama and Gemma.
- Backend analytics and report analysis endpoints.

## Technology Stack

### Backend
- Python
- FastAPI
- ChromaDB
- Sentence Transformers (`all-MiniLM-L6-v2`)
- Ollama (`gemma3:1b`)
- PyMuPDF

### Frontend
- React
- Vite
- Leaflet
- React Leaflet

## Project Structure

    defence-intelligence-platform/
    ├── backend/
    │   ├── data_processing/
    │   ├── datasets/
    │   │   ├── processed/
    │   │   └── raw/
    │   ├── tests/
    │   ├── main.py
    │   ├── rag_service.py
    │   ├── embedding_service.py
    │   ├── vector_store.py
    │   ├── gemini_service.py
    │   ├── ucdp_service.py
    │   ├── ucdp_routes.py
    │   └── requirements.txt
    └── frontend/
        ├── src/
        ├── package.json
        └── vite.config.js

## Local Setup

### 1. Prerequisites

Install Python, Node.js, npm, and Ollama.

Pull the local language model:

    ollama pull gemma3:1b

Keep Ollama running while using the RAG assistant.

### 2. Backend

Open a terminal:

    cd backend
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn main:app --reload

Backend API:

    http://127.0.0.1:8000

Interactive API documentation:

    http://127.0.0.1:8000/docs

### 3. Frontend

Open another terminal:

    cd frontend
    npm install
    npm run dev

Open the local frontend URL printed by Vite, normally:

    http://localhost:5173

## Main API Endpoints

- GET `/health`
- GET `/reports`
- GET `/reports/{report_id}`
- GET `/analytics`
- POST `/analyze/{report_id}`
- POST `/documents/upload`
- GET `/documents`
- POST `/ask`
- GET `/ucdp/summary`
- GET `/ucdp/events`
- GET `/ucdp/states`
- GET `/ucdp/years`
- GET `/ucdp/categories`

## UCDP Dataset

The project uses the Uppsala Conflict Data Program (UCDP) Georeferenced Event Dataset, version 26.1, for historical India conflict-event analysis.

Dataset source, attribution, citations, and processing instructions are documented in:

`backend/datasets/README.md`

The raw global dataset is not included in this repository. Download it separately from:

https://ucdp.uu.se/downloads/

Processed India-specific files are included under `backend/datasets/processed/`.

## Important Limitations

- Demonstration reports are synthetic examples, not live intelligence feeds.
- Report risk labels and demonstration analysis are rule-based and are not validated operational threat assessments.
- UCDP records are historical recorded conflict events, not current military deployments or real-time threat indicators.
- Fatality figures are estimates and should be interpreted with the dataset documentation.
- RAG answers depend on the content and quality of uploaded documents and should be checked against their cited sources.
- Multi-location retrieval has been tested for weather-report comparisons; broader comparison categories require further validation.
- Document upload currently supports PDF and TXT files.
- Local AI generation requires Ollama and the downloaded Gemma model.
- Map tiles and Google Fonts may require an internet connection.

## Privacy and Responsible Use

This is an academic demonstration platform. Do not upload classified, confidential, or restricted defence information. Use public, synthetic, or otherwise authorised data only.

## Academic Project

Developed as a B.Tech Computer Science and Engineering (AI/ML) major project at IILM University, Greater Noida.
