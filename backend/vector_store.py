
from pathlib import Path

import chromadb
import chromadb.config

from embedding_service import generate_embedding


# Local vector database
DB_PATH = Path(__file__).parent / "chroma_db_local"

# Cosine distance threshold.
# Lower distance means greater similarity.
SIMILARITY_DISTANCE_THRESHOLD = 0.65
RELATIVE_DISTANCE_MARGIN = 0.10

_client = None
_collection = None


def _get_collection():
    global _client, _collection

    if _collection is None:
        _client = chromadb.PersistentClient(
            path=str(DB_PATH),
            settings=chromadb.config.Settings(
                anonymized_telemetry=False
            )
        )

        _collection = _client.get_or_create_collection(
            name="intelligence_documents",
            embedding_function=None,
            metadata={"hnsw:space": "cosine"}
        )

    return _collection


def add_chunks(
    document_id: str,
    filename: str,
    chunks: list[str]
) -> int:
    """Generate embeddings and store document chunks."""

    if not chunks:
        raise ValueError("No chunks provided.")

    ids = []
    embeddings = []
    metadatas = []
    valid_chunks = []

    for index, chunk in enumerate(chunks):
        if not chunk.strip():
            continue

        ids.append(f"{document_id}_chunk_{index}")

        embeddings.append(
            generate_embedding(chunk, "RETRIEVAL_DOCUMENT")
        )

        metadatas.append({
            "document_id": document_id,
            "filename": filename,
            "chunk_index": index
        })

        valid_chunks.append(chunk)

    if not valid_chunks:
        raise ValueError("No valid text chunks found.")

    _get_collection().upsert(
        ids=ids,
        embeddings=embeddings,
        documents=valid_chunks,
        metadatas=metadatas
    )

    return len(valid_chunks)


def add_processed_chunks(
    document_id: str,
    records: dict
) -> int:
    """Store processed chunks with their metadata."""

    if not records or not records.get("ids"):
        raise ValueError("No valid text chunks found.")

    embeddings = []

    for text in records["documents"]:
        embeddings.append(
            generate_embedding(text, "RETRIEVAL_DOCUMENT")
        )

    _get_collection().upsert(
        ids=records["ids"],
        embeddings=embeddings,
        documents=records["documents"],
        metadatas=records["metadatas"]
    )

    return len(records["ids"])


def _normalize_chunk_text(text: str) -> str:
    """
    Normalize whitespace for exact-content duplicate detection.

    Does not remove words, change case, or perform fuzzy matching.
    """
    return " ".join(text.split())


def search_similar(
    query: str,
    n_results: int = 3
) -> list[dict]:
    """
    Retrieve relevant chunks using cosine distance filtering.

    Retrieves extra candidates so duplicate chunks do not occupy
    all available result positions. Original database records
    remain unchanged.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if n_results < 1:
        raise ValueError("n_results must be at least 1.")

    collection = _get_collection()
    total_documents = collection.count()

    if total_documents == 0:
        return []

    query_embedding = generate_embedding(
        query,
        "RETRIEVAL_QUERY"
    )

    # Retrieve additional candidates to allow deduplication.
    candidate_count = min(
        total_documents,
        max(n_results * 5, n_results)
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=candidate_count,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    # Stop if ChromaDB returned no search results.
    if not results["ids"] or not results["ids"][0]:
        return []

    # Calculate a relative distance cutoff based on the best match.
    best_distance = results["distances"][0][0]

    relative_cutoff = min(
        SIMILARITY_DISTANCE_THRESHOLD,
        best_distance + RELATIVE_DISTANCE_MARGIN
    )

    matches = []
    seen_content = set()

    for index in range(len(results["ids"][0])):

        text = results["documents"][0][index]
        metadata = results["metadatas"][0][index]
        distance = results["distances"][0][index]

        # Exclude chunks that are too far from the best match.
        if distance > relative_cutoff:
            continue

        # Detect identical content, ignoring whitespace differences.
        normalized_text = _normalize_chunk_text(text)

        if not normalized_text:
            continue

        if normalized_text in seen_content:
            continue

        seen_content.add(normalized_text)

        matches.append({
            "text": text,
            "metadata": metadata,
            "distance": distance
        })

        if len(matches) >= n_results:
            break

    return matches

def list_documents() -> list[dict]:
    """List uploaded documents and their chunk counts."""

    results = _get_collection().get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:
        document_id = metadata["document_id"]
        filename = metadata["filename"]

        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "filename": filename,
                "chunks_stored": 0
            }

        documents[document_id]["chunks_stored"] += 1

    return list(documents.values())
