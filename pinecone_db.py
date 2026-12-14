import os
import hashlib

from dotenv import load_dotenv
from pinecone import Pinecone

load_dotenv()

INDEX_NAME = "codebase-intelligence"
DIMENSION = 384
NAMESPACE = "codebase"

api_key = os.getenv("PINECONE_API_KEY")

if not api_key:
    raise ValueError("PINECONE_API_KEY not found in .env")

pc = Pinecone(api_key=api_key)


def connect_to_pinecone():
    existing_indexes = [
        index.name for index in pc.indexes.list()
    ]

    if INDEX_NAME not in existing_indexes:
        print("Creating Pinecone index...")

        pc.indexes.create(
            name=INDEX_NAME,
            schema={
                "fields": {
                    "vector": {
                        "type": "dense_vector",
                        "dimension": DIMENSION,
                        "metric": "cosine"
                    }
                }
            },
            deployment={
                "deployment_type": "managed",
                "cloud": "aws",
                "region": "us-east-1"
            }
        )

        print("Index created successfully!")

    else:
        print("Index already exists.")

    index = pc.Index(name=INDEX_NAME)

    print("Connected to:", INDEX_NAME)

    return index



def upsert_embeddings(index, embedded_chunks):
    documents = []

    for chunk in embedded_chunks:
        unique_key = (
            f"{chunk['file_path']}:"
            f"{chunk['type']}:"
            f"{chunk['name']}:"
            f"{chunk['start_line']}"
        )

        vector_id = hashlib.sha256(
            unique_key.encode()
        ).hexdigest()

        document = {
            "_id": vector_id,
            "vector": chunk["embedding"],
            "file_path": chunk["file_path"],
            "name": chunk["name"],
            "type": chunk["type"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"],
            "content": chunk["content"]
        }

        if chunk.get("class_name") is not None:
            document["class_name"] = chunk["class_name"]

        documents.append(document)

    if not documents:
        print("No embeddings to upload.")
        return

    response = index.documents.upsert(
        namespace=NAMESPACE,
        documents=documents
    )

    print("Upload response:", response)
    print("Submitted records:", len(documents))
