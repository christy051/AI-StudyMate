import hashlib

from pdf_chunker import chunk_pdf
from embeddings import generate_embedding, generate_query_embedding
from vector_store import (
    initialize_db,
    store_embedding,
    count_embeddings,
    search_similar
)

# Initialize database
initialize_db()

# Generate a unique document ID
with open("sample.pdf", "rb") as file:
    document_id = hashlib.sha256(file.read()).hexdigest()

# Extract PDF chunks
chunks = chunk_pdf("sample.pdf")

print("Total PDF chunks:", len(chunks))

# Generate and store test embeddings
for chunk in chunks[:3]:
    embedding = generate_embedding(chunk["text"])

    store_embedding(chunk, embedding, document_id)

    print(f"Stored chunk {chunk['chunk_id']} "
          f"from page {chunk['page_number']}")

# Verify local storage
print("Total stored embeddings:", count_embeddings(document_id))

# Test semantic search
question = "What is web application?"

query_embedding = generate_query_embedding(question)

results = search_similar(
    query_embedding,
    document_id,
    limit=2
)

print("\nSearch Results:")

for result in results:
    print("Page:", result["page_number"])
    print("Similarity:", result["similarity"])
    print("Text:", result["text"])
    print("-" * 50)

print("\nBackend test completed successfully!")