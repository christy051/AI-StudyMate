
import sqlite3
import json
import numpy as np

DB_NAME = "vector_store.db"


# Initialize local database
def initialize_db():

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute("PRAGMA journal_mode=WAL")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS embeddings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id TEXT NOT NULL,
                text TEXT NOT NULL,
                page_number INTEGER,
                chunk_id INTEGER NOT NULL,
                embedding TEXT NOT NULL,
                UNIQUE(document_id, chunk_id)
            )
        """)


# Store a single embedding
def store_embedding(chunk, embedding, document_id):

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute("""
            INSERT OR REPLACE INTO embeddings
            (
                document_id,
                text,
                page_number,
                chunk_id,
                embedding
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            document_id,
            chunk["text"],
            chunk["page_number"],
            chunk["chunk_id"],
            json.dumps(embedding)
        ))


# Store multiple embeddings in one transaction
def store_batch_embeddings(
    chunks,
    embeddings,
    document_id
):

    if len(chunks) != len(embeddings):

        raise ValueError(
            "Chunk and embedding counts do not match."
        )

    records = []

    for chunk, embedding in zip(chunks, embeddings):

        records.append((
            document_id,
            chunk["text"],
            chunk["page_number"],
            chunk["chunk_id"],
            json.dumps(embedding)
        ))

    with sqlite3.connect(DB_NAME) as conn:

        conn.executemany("""
            INSERT OR REPLACE INTO embeddings
            (
                document_id,
                text,
                page_number,
                chunk_id,
                embedding
            )
            VALUES (?, ?, ?, ?, ?)
        """, records)


# Count stored embeddings for a document
def count_embeddings(document_id):

    with sqlite3.connect(DB_NAME) as conn:

        result = conn.execute("""
            SELECT COUNT(*)
            FROM embeddings
            WHERE document_id = ?
        """, (document_id,)).fetchone()

    return result[0]


# Find already processed chunk IDs
def get_existing_chunk_ids(document_id):

    with sqlite3.connect(DB_NAME) as conn:

        rows = conn.execute("""
            SELECT chunk_id
            FROM embeddings
            WHERE document_id = ?
        """, (document_id,)).fetchall()

    return {row[0] for row in rows}


# Search similar embeddings using cosine similarity
def search_similar(
    query_embedding,
    document_id,
    limit=5
):

    with sqlite3.connect(DB_NAME) as conn:

        rows = conn.execute("""
            SELECT
                text,
                page_number,
                chunk_id,
                embedding
            FROM embeddings
            WHERE document_id = ?
        """, (document_id,)).fetchall()

    if not rows:

        return []

    query_vector = np.array(
        query_embedding,
        dtype=np.float32
    )

    query_norm = np.linalg.norm(query_vector)

    results = []

    for text, page_number, chunk_id, embedding in rows:

        stored_vector = np.array(
            json.loads(embedding),
            dtype=np.float32
        )

        if stored_vector.shape != query_vector.shape:

            continue

        denominator = (
            query_norm *
            np.linalg.norm(stored_vector)
        )

        similarity = (
            np.dot(query_vector, stored_vector)
            / denominator
            if denominator else 0.0
        )

        results.append({
            "text": text,
            "page_number": page_number,
            "chunk_id": chunk_id,
            "similarity": float(similarity)
        })

    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return results[:limit]
