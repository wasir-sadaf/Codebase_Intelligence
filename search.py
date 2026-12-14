
from pinecone import DenseVectorQuery

from embedding import embed_query
from pinecone_db import connect_to_pinecone, NAMESPACE

TOP_K = 3


def search_code(index, query):
    query_vector = embed_query(query)

    results = index.documents.search(
        namespace=NAMESPACE,
        top_k=TOP_K,
        score_by=[
            DenseVectorQuery(
                field="vector",
                values=query_vector
            )
        ],
        include_fields=[
            "file_path",
            "name",
            "type",
            "start_line",
            "end_line",
            "content"
        ]
    )

    print("\n========== SEARCH RESULTS ==========")

    if not results.matches:
        print("No matching code found.")
        return

    for i, match in enumerate(results.matches, start=1):
        print(f"\nResult {i}")
        print("File:", match.file_path)
        print("Name:", match.name)
        print("Type:", match.type)
        print("Lines:", match.start_line, "-", match.end_line)
        print("Similarity:", round(match.score, 4))
        print("\nCode:")
        print(match.content)


if __name__ == "__main__":
    index = connect_to_pinecone()

    while True:
        query = input("\nAsk about your code (or 'exit'): ")

        if query.lower() == "exit":
            break

        search_code(index, query)
