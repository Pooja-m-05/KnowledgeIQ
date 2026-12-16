
from services.search_service import semantic_search
from services.gemini_service import generate_response

from database.crud import (
    get_document_by_id,
    save_chat_history
)


def answer_question(
    question,
    document_id=None,
    top_k=5,
    score_threshold=0.40,
    user_id=None
):
    """
    Generate answers using retrieved document context
    and automatically save chat history.
    """

    # Step 1: Validate the question
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    # Step 2: Validate top_k
    if not isinstance(top_k, int) or top_k <= 0:
        raise ValueError("top_k must be a positive integer.")

    # Step 3: Validate similarity threshold
    if (
        not isinstance(score_threshold, (int, float))
        or not 0 <= score_threshold <= 1
    ):
        raise ValueError(
            "Score threshold must be between 0 and 1."
        )

    # Step 4: Retrieve relevant passages
    search_results = semantic_search(
        query=question,
        limit=top_k,
        document_id=document_id,
        score_threshold=score_threshold
    )

    print("Retrieved passages:", len(search_results))

    # Step 5: Handle empty search results
    if not search_results:

        answer = (
            "No sufficiently relevant information "
            "was found in your documents. "
            "Try changing your question or lowering "
            "the similarity threshold."
        )

        # Save chat history
        if user_id is not None:
            save_chat_history(
                user_id=user_id,
                search_query=question,
                generated_answer=answer,
                results_count=0
            )

        return {
            "question": question,
            "answer": answer,
            "sources": []
        }

    # Step 6: Remove duplicate passages
    unique_results = []

    seen_chunks = set()

    for result in search_results:

        chunk_key = (
            result.get("document_id"),
            result.get("chunk_index")
        )

        if chunk_key not in seen_chunks:

            seen_chunks.add(chunk_key)

            unique_results.append(result)

    print("Unique passages:", len(unique_results))

    # Step 7: Build document context and source references
    context_parts = []

    sources = []

    document_cache = {}

    for result in unique_results:

        current_document_id = result["document_id"]

        # Retrieve document details only once per document
        if current_document_id not in document_cache:

            document_cache[current_document_id] = (
                get_document_by_id(current_document_id)
            )

        document = document_cache[current_document_id]

        if document is None:
            continue

        document_name = document.document_name

        page_number = result.get("page_number")

        # Create citation label
        if page_number is None:

            citation = f"[{document_name}]"

        else:

            citation = f"[{document_name}, Page {page_number}]"

        source_number = len(sources) + 1

        # Add retrieved passage to context
        context_parts.append(
            f"""
            Source {source_number}: {citation}

            Content:
            {result['text']}
            """
        )

        # Store source information
        sources.append({

            "source_number": source_number,

            "document_id": current_document_id,

            "document_name": document_name,

            "chunk_index": result.get("chunk_index"),

            "page_number": page_number,

            "similarity_score": result.get("similarity_score"),

            "text": result.get("text")

        })

    # Step 8: Check source availability
    if not sources:

        answer = "Unable to retrieve source document information."

        if user_id is not None:
            save_chat_history(
                user_id=user_id,
                search_query=question,
                generated_answer=answer,
                results_count=0
            )

        return {
            "question": question,
            "answer": answer,
            "sources": []
        }

    # Step 9: Combine retrieved passages
    context = "\n\n".join(context_parts)

    # Step 10: Create RAG prompt
    prompt = f"""
    You are KnowledgeIQ, an intelligent knowledge assistant.

    Your task is to answer the user's question
    using ONLY the information provided below.

    INSTRUCTIONS:

    1. Use relevant information from the documents.
    2. Do not invent or assume facts.
    3. If information is insufficient, clearly say so.
    4. Provide a clear and structured answer.
    5. Cite sources for important claims.
    6. Use the exact source citation labels provided.
    7. If documents contain conflicting information,
       mention the conflict.

    DOCUMENT CONTEXT:

    {context}

    USER QUESTION:

    {question}

    ANSWER:
    """

    # Step 11: Generate answer using Gemini
    answer = generate_response(prompt)

    # Step 12: Save question and answer in MySQL
    if user_id is not None:

        save_chat_history(
            user_id=user_id,
            search_query=question,
            generated_answer=answer,
            results_count=len(sources)
        )

        print("Question and answer saved to Chat History!")

    # Step 13: Return final result
    return {

        "question": question,

        "answer": answer,

        "sources": sources

    }


print("KnowledgeIQ RAG service loaded successfully!")
