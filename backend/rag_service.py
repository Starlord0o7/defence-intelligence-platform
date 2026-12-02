
import re

from vector_store import search_similar
from gemini_service import generate_answer


def _normalise_location(value: str) -> str:
    """Normalise location text for reliable phrase matching."""
    value = value.lower()
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    return " ".join(value.split())


def _get_chunk_locations(metadata: dict) -> set[str]:
    """Return locations belonging to an individual chunk."""
    raw_locations = metadata.get("locations") or ""

    if isinstance(raw_locations, list):
        values = raw_locations
    else:
        values = raw_locations.split(",")

    return {
        _normalise_location(value)
        for value in values
        if _normalise_location(value)
    }


def _extract_question_locations(question: str) -> list[str]:
    """
    Identify explicit directional location phrases in a question.

    Supports examples such as:
    northern sector
    northern border
    eastern mountain pass
    eastern mountain passes
    """
    normalised = _normalise_location(question)

    pattern = (
        r"\b(?:northern|southern|eastern|western|central)\s+"
        r"(?:sector|border(?:\s+zone)?|"
        r"mountain\s+pass(?:es)?|valley|region)\b"
    )

    matches = re.findall(pattern, normalised)

    # Preserve order while removing duplicates.
    return list(dict.fromkeys(matches))


def _result_matches_location(
    result: dict,
    requested_location: str
    ) -> bool:
    """Match a requested location inside chunk-level metadata."""
    metadata = result.get("metadata") or {}
    chunk_locations = _get_chunk_locations(metadata)

    requested = _normalise_location(requested_location)

    # Handle the singular/plural variation in mountain pass names.
    requested = re.sub(r"\bpasses\b", "pass", requested)

    for stored_location in chunk_locations:
        stored = re.sub(r"\bpasses\b", "pass", stored_location)

        if (
            stored == requested
            or f" {requested} " in f" {stored} "
        ):
            return True

    return False

def _filter_by_question_location(
    question: str,
    results: list[dict]
) -> list[dict]:
    """
    Keep only results matching explicitly identified locations.

    If no recognised location is present, retain the original results.
    """
    locations = _extract_question_locations(question)

    if not locations:
        return results

    return [
        result
        for result in results
        if any(
            _result_matches_location(result, location)
            for location in locations
        )
    ]


def _retrieve_location_results(question, locations):
    combined_results = []
    seen_chunks = set()
    seen_content = set()

    for location in locations:
        # Use location-focused search terms instead of the
        # complete comparison question.
        targeted_query = (
            f"{location} weather heavy rainfall "
            "road transportation waterlogging "
            "road closures flood warnings "
            "emergency advisory resupply roads"
        )


        location_results = search_similar(
            targeted_query,
            n_results=5
        )

        for result in location_results:
            if not _result_matches_location(result, location):
                continue

            metadata = result.get("metadata") or {}

            document_id = metadata.get(
                "document_id",
                metadata.get("filename", "unknown")
            )

            chunk_index = metadata.get("chunk_index", 0)
            chunk_id = (document_id, chunk_index)

            normalised_text = " ".join(
                result.get("text", "").split()
            )

            if not normalised_text:
                continue

            if (
                chunk_id in seen_chunks
                or normalised_text in seen_content
            ):
                continue

            seen_chunks.add(chunk_id)
            seen_content.add(normalised_text)
            combined_results.append(result)


    return combined_results

def ask_question(question: str) -> dict:
    """Retrieve relevant chunks and generate a grounded answer."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    locations = _extract_question_locations(question)

    if locations:
        # Search independently for each mentioned location.
        results = _retrieve_location_results(
            question,
            locations
        )
    else:
        # Preserve normal single-query retrieval behaviour.
        results = search_similar(
            question,
            n_results=5
        )

    if not results:
        return {
            "question": question,
            "answer": "No relevant documents were found.",
            "sources": []
        }

    # Final location check for explicitly located questions.
    results = _filter_by_question_location(
        question,
        results
    )

    if not results:
        return {
            "question": question,
            "answer": (
                "No relevant documents matching the requested "
                "location were found."
            ),
            "sources": []
        }

    context_parts = []
    sources = []
    seen_chunks = set()
    seen_content = set()

    for result in results:
        metadata = result.get("metadata") or {}

        filename = metadata.get(
            "filename",
            "Unknown document"
        )

        document_id = metadata.get(
            "document_id",
            filename
        )

        chunk_index = metadata.get("chunk_index", 0)

        chunk_id = (document_id, chunk_index)

        if chunk_id in seen_chunks:
            continue

        seen_chunks.add(chunk_id)

        text = result.get("text", "")
        normalised_text = " ".join(text.split())

        if not normalised_text or normalised_text in seen_content:
            continue

        seen_content.add(normalised_text)

        page_num = metadata.get("page", 1)
        title = metadata.get("title", filename)
        source_name = metadata.get("source", "")
        category = metadata.get("category", "General")
        date = metadata.get("date", "")
        chunk_locations = metadata.get("locations", "")

        source_details = [
            f"Filename: {filename}",
            f"Title: {title}",
            f"Page: {page_num}",
            f"Category: {category}",
            f"Chunk locations: {chunk_locations or 'Not specified'}"
        ]

        if source_name:
            source_details.append(f"Source: {source_name}")

        if date:
            source_details.append(f"Date: {date}")

        context_parts.append(
            "\n".join(source_details)
            + f"\nDocument content:\n{text}"
        )

        sources.append({
            "document_id": document_id,
            "filename": filename,
            "title": title,
            "source": source_name,
            "chunk_index": chunk_index,
            "page": page_num,
            "category": category,
            "date": date
        })

    if not context_parts:
        return {
            "question": question,
            "answer": "No relevant documents were found.",
            "sources": []
        }

    context = "\n\n---\n\n".join(context_parts)

    answer = generate_answer(question, context)

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
