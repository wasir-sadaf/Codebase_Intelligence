
from scanner import scan_repository
from chunker import extract_chunks
from dependency import build_dependencies
from embedding import generate_embeddings
from pinecone_db import connect_to_pinecone, upsert_embeddings

repository_path = "data"

files_with_chunks = []
all_chunks = []

for file in scan_repository(repository_path):
    chunks = extract_chunks(
        file["file_path"],
        file["content"]
    )

    all_chunks.extend(chunks)

    files_with_chunks.append({
        "file_path": file["file_path"],
        "chunks": chunks
    })


# Build dependencies
dependencies = build_dependencies(files_with_chunks)

print("\n========== DEPENDENCIES ==========")

for dependency in dependencies:
    print(dependency["source"], "-->", dependency["target"])


# Generate embeddings
print("\n========== GENERATING EMBEDDINGS ==========")

embedded_chunks = generate_embeddings(all_chunks)

print("\nTotal embedded chunks:", len(embedded_chunks))


# Connect to Pinecone
print("\n========== PINECONE CONNECTION ==========")

index = connect_to_pinecone()


# Upload embeddings
print("\n========== UPLOADING EMBEDDINGS ==========")

upsert_embeddings(index, embedded_chunks)


# Verify upload
print("\n========== INDEX STATISTICS ==========")

stats = index.describe_index_stats()

print("Total vectors:", stats.total_vector_count)
print("Dimensions:", stats.dimension)
