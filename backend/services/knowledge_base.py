import json
from pathlib import Path

from backend.services.embedding_service import embed_text, cosine_similarity


KNOWLEDGE_DIR = Path("data/knowledge")
INDEX_PATH = Path("data/knowledge_index.json")


def load_documents():
    documents = []

    for file_path in KNOWLEDGE_DIR.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8")

        documents.append({
            "source": file_path.name,
            "text": text,
        })

    return documents


def chunk_text(text: str, chunk_size: int = 700):
    words = text.split()

    chunks = []

    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

    return chunks


def build_index():

    documents = load_documents()

    index = []

    for document in documents:

        chunks = chunk_text(document["text"])

        for chunk in chunks:

            embedding = embed_text(chunk)

            index.append({
                "source": document["source"],
                "text": chunk,
                "embedding": embedding,
            })

    INDEX_PATH.write_text(
        json.dumps(index),
        encoding="utf-8",
    )

    print(f"Knowledge index created with {len(index)} chunks.")


def search_knowledge(query: str, top_k: int = 3):

    if not INDEX_PATH.exists():
        raise FileNotFoundError(
            "Knowledge index does not exist. "
            "Run build_index() first."
        )

    index = json.loads(
        INDEX_PATH.read_text(encoding="utf-8")
    )

    query_embedding = embed_text(query)

    results = []

    for item in index:

        score = cosine_similarity(
            query_embedding,
            item["embedding"],
        )

        results.append({
            "source": item["source"],
            "text": item["text"],
            "score": score,
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True,
    )

    return results[:top_k]
