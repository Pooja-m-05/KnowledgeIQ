
from services.embedding_service import generate_embedding
from services.qdrant_service import client

from config import COLLECTION_NAME

from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue
)


def semantic_search(
    query,
    limit=5,
    document_id=None,
    score_threshold=0.40
):
    """
    Search relevant document chunks using vector similarity.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    if (
        not isinstance(score_threshold, (int, float))
        or not 0 <= score_threshold <= 1
    ):
        raise ValueError(
            "Score threshold must be between 0 and 1."
        )

    query_vector = generate_embedding(query)

    query_filter = None

    if document_id is not None:
        query_filter = Filter(
            must=[
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id)
                )
            ]
        )

    search_results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=query_filter,
        limit=limit,
        with_payload=True
    ).points

    results = []

    for point in search_results:

        if point.score < score_threshold:
            continue

        payload = point.payload or {}

        results.append({
            "document_id": payload.get("document_id"),
            "text": payload.get("text"),
            "chunk_index": payload.get("chunk_index"),
            "page_number": payload.get("page_number"),
            "similarity_score": point.score
        })

    print("Semantic search completed successfully!")
    print("Results retrieved:", len(search_results))
    print("Relevant results:", len(results))
    print("Similarity threshold:", score_threshold)

    return results


def get_all_document_chunks(document_id):
    """
    Retrieve all stored chunks belonging to one document.
    Does not use vector similarity or a score threshold.
    """

    if not isinstance(document_id, int) or document_id <= 0:
        raise ValueError("Invalid document ID.")

    document_filter = Filter(
        must=[
            FieldCondition(
                key="document_id",
                match=MatchValue(value=document_id)
            )
        ]
    )

    results = []

    next_offset = None

    while True:

        response = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=document_filter,
            limit=100,
            offset=next_offset,
            with_payload=True,
            with_vectors=False
        )

        points, next_offset = response

        for point in points:

            payload = point.payload or {}

            results.append({
                "document_id": payload.get("document_id"),
                "text": payload.get("text"),
                "chunk_index": payload.get("chunk_index"),
                "page_number": payload.get("page_number")
            })

        if next_offset is None:
            break

    results.sort(
        key=lambda item: (
            item["chunk_index"]
            if item["chunk_index"] is not None
            else 0
        )
    )

    print("Document chunk retrieval completed!")
    print("Document ID:", document_id)
    print("Total chunks:", len(results))

    return results


print("KnowledgeIQ semantic search service loaded successfully!")
