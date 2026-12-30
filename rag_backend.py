
import io
import hashlib

from pdf_chunker import chunk_pdf

from embeddings import (
    generate_batch_embeddings,
    generate_query_embedding
)

from vector_store import (
    initialize_db,
    store_batch_embeddings,
    get_existing_chunk_ids,
    search_similar
)

BATCH_SIZE = 20


# Process uploaded PDF
def process_document(
    uploaded_file,
    progress_callback=None
):

    initialize_db()

    # Read PDF bytes
    pdf_bytes = uploaded_file.getvalue()

    # Generate unique document ID
    document_id = hashlib.sha256(
        pdf_bytes
    ).hexdigest()

    # Extract and chunk PDF
    chunks = chunk_pdf(
        io.BytesIO(pdf_bytes)
    )

    total_chunks = len(chunks)

    if total_chunks == 0:

        raise ValueError(
            "No extractable text found in PDF."
        )

    # Find previously processed chunks
    existing_ids = get_existing_chunk_ids(
        document_id
    )

    # Select only unfinished chunks
    pending_chunks = [
        chunk
        for chunk in chunks
        if chunk["chunk_id"] not in existing_ids
    ]

    processed_chunks = (
        total_chunks - len(pending_chunks)
    )

    # Display existing progress
    if progress_callback:

        progress_callback(
            processed_chunks / total_chunks
        )

    # Reuse fully processed documents
    if not pending_chunks:

        return document_id, total_chunks

    # Process remaining chunks in batches
    for start in range(
        0,
        len(pending_chunks),
        BATCH_SIZE
    ):

        batch = pending_chunks[
            start:start + BATCH_SIZE
        ]

        texts = [
            chunk["text"]
            for chunk in batch
        ]

        # Generate batch embeddings
        embeddings = generate_batch_embeddings(
            texts
        )

        # Save batch to local database
        store_batch_embeddings(
            batch,
            embeddings,
            document_id
        )

        processed_chunks += len(batch)

        # Update progress bar
        if progress_callback:

            progress_callback(
                processed_chunks / total_chunks
            )

    return document_id, total_chunks


# Retrieve relevant PDF context
def retrieve_context(
    question,
    document_id,
    limit=5
):

    query_embedding = generate_query_embedding(
        question
    )

    results = search_similar(
        query_embedding,
        document_id,
        limit
    )

    context = "\n\n".join(
        f"Page {result['page_number']}:\n"
        f"{result['text']}"
        for result in results
    )

    return context
