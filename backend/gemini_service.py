import requests

# Local Ollama API endpoint
OLLAMA_URL = "http://localhost:11434/api/generate"

# Locally installed model
OLLAMA_MODEL = "gemma3:1b"


def generate_answer(question: str, context: str) -> str:
    """Generate a concise, evidence-grounded answer using local Ollama."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not context or not context.strip():
        return "No relevant document information was found."

    prompt = f"""You answer questions using the supplied documents only.

QUESTION:
{question}

DOCUMENTS:
{context}

INSTRUCTIONS:
- Answer every part of the question.
- If the question specifies a location, use facts belonging to that location. Do not substitute information from another location.
- Read all documents before answering.
- Include relevant causes, actions, dates and advisory details when available.
- Do not invent or assume facts.
- If a requested detail is missing, say so.
- Ignore document information that does not answer the question.
- Write a direct answer in 2 to 4 sentences.

ANSWER:
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0,
                    "num_predict": 180
                }
            },
            timeout=180
        )

        response.raise_for_status()

        answer = response.json().get("response", "").strip()

        if not answer:
            return "The local AI model did not generate an answer."

        return answer

    except requests.RequestException as error:
        raise RuntimeError(
            f"Local Ollama generation failed: {error}"
        ) from error
