
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768
BATCH_SIZE = 20


# Generate a single embedding
def generate_embedding(
    text,
    task_type="RETRIEVAL_DOCUMENT"
):

    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=EMBEDDING_DIMENSION
        )
    )

    return response.embeddings[0].values


# Generate multiple embeddings in one request
def generate_batch_embeddings(texts):

    if not texts:
        return []

    all_embeddings = []

    for start in range(0, len(texts), BATCH_SIZE):

        batch = texts[start:start + BATCH_SIZE]

        response = client.models.embed_content(
            model=MODEL_NAME,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT",
                output_dimensionality=EMBEDDING_DIMENSION
            )
        )

        embeddings = [
            item.values
            for item in response.embeddings
        ]

        if len(embeddings) != len(batch):
            raise ValueError(
                "Embedding count does not match chunk count."
            )

        all_embeddings.extend(embeddings)

    return all_embeddings


# Generate embedding for student questions
def generate_query_embedding(question):

    return generate_embedding(
        question,
        task_type="RETRIEVAL_QUERY"
    )
