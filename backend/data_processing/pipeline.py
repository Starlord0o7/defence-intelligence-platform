"""End-to-end processing: file -> cleaned, chunked, labelled records."""
from pathlib import Path

from .categorizer import categorize
from .chunking import chunk_text
from .cleaning import clean_text, remove_repeated_lines
from .extraction import extract_pages
from .metadata import extract_document_date, extract_document_title, extract_source
from .ner import extract_entities
from .risk import score_text


def process_document(
    file_path: str,
    filename: str | None = None,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> dict:
    """Process a PDF or TXT file into intelligence-ready records.

    Returns:
        {
          "filename": str,
          "title": str,
          "source": str,
          "date": "YYYY-MM-DD" or "",
          "category": str,
          "category_explanation": str,
          "threat_assessment": {...},
          "risk": {...},
          "page_count": int,
          "status": "Processed",
          "chunks": [
            {"text", "filename", "page", "chunk_index", "date",
             "category", "risk_score", "priority", "matched_keywords"}
          ]
        }
    Page numbers are kept per chunk: chunks never span two pages.
    """
    name = filename or Path(file_path).name

    pages = extract_pages(file_path)
    # Extract metadata from raw first page before cleaning
    raw_first_page = pages[0]["text"]
    doc_date = extract_document_date(raw_first_page)
    doc_title = extract_document_title(raw_first_page, filename=name)
    doc_source = extract_source(raw_first_page)

    pages = remove_repeated_lines(pages)
    pages = [{**p, "text": clean_text(p["text"])} for p in pages]
    pages = [p for p in pages if p["text"]]

    if not pages:
        raise ValueError("No readable text left after cleaning.")

    full_text = "\n\n".join(p["text"] for p in pages)
    cat_result = categorize(full_text)
    doc_entities = extract_entities(full_text)

    chunks = []
    for page in pages:
        for text in chunk_text(page["text"], chunk_size, overlap):
            chunk_entities = extract_entities(text)
            risk = score_text(text)
            chunks.append({
                "text": text,
                "locations": chunk_entities["locations"],
                "filename": name,
                "page": page["page"],
                "chunk_index": len(chunks),
                "date": doc_date,
                "category": categorize(text)["category"],
                "risk_score": risk["risk_score"],
                "priority": risk["priority"],
                "matched_keywords": risk["matched_keywords"],
            })

    top = max(chunks, key=lambda c: c["risk_score"])
    doc_risk = score_text(full_text)
    doc_risk["risk_score"] = top["risk_score"]
    doc_risk["priority"] = top["priority"]
    doc_risk["reasoning"] = (
        f"Peak threat assessed at {top['risk_score']}/100 ({top['priority']} Priority) "
        f"on page {top['page']} (chunk {top['chunk_index']}). "
        f"{doc_risk['reasoning']}"
    )

    return {
        "filename": name,
        "title": doc_title,
        "source": doc_source,
        "date": doc_date,
        "category": cat_result["category"],
        "category_explanation": cat_result.get("explanation", ""),
        "threat_assessment": doc_risk,
        "risk": doc_risk,
        "page_count": len(pages),
        "status": "Processed",
        "entities": doc_entities,
        "chunks": chunks,
    }


def to_vector_store_records(result: dict, document_id: str) -> dict:
    """Convert process_document() output to ChromaDB-ready lists.

    Each chunk stores its own locations. Document-wide locations are
    preserved separately in document_locations.
    """
    ids, documents, metadatas = [], [], []

    document_locations_str = ", ".join(
        result.get("entities", {}).get("locations", [])
    )
    units_str = ", ".join(
        result.get("entities", {}).get("military_units", [])
    )

    for c in result["chunks"]:
        ids.append(f"{document_id}_chunk_{c['chunk_index']}")
        documents.append(c["text"])

        chunk_locations_str = ", ".join(c.get("locations", []))

        metadatas.append({
            "document_id": document_id,
            "filename": c["filename"],
            "title": result.get("title", c["filename"]),
            "source": result.get("source", "Unspecified Source"),
            "chunk_index": c["chunk_index"],
            "page": c["page"],
            "date": c["date"] or "",
            "category": c["category"],
            "risk_score": c["risk_score"],
            "priority": c["priority"],
            "locations": chunk_locations_str,
            "document_locations": document_locations_str,
            "military_units": units_str,
        })

    return {"ids": ids, "documents": documents, "metadatas": metadatas}
