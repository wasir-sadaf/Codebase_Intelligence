
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(chunks):
    code_chunks = [
        chunk for chunk in chunks
        if chunk["type"] != "import"
    ]

    if not code_chunks:
        return []

    texts = [
        chunk["content"] for chunk in code_chunks
    ]

    vectors = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    embedded_chunks = []

    for chunk, vector in zip(code_chunks, vectors):
        embedded_chunks.append({
            **chunk,
            "embedding": vector.tolist()
        })

    return embedded_chunks


def embed_query(query):
    vector = model.encode(query)
    return vector.tolist()
