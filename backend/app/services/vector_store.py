
import chromadb
from pathlib import Path
import uuid
from fastembed import TextEmbedding

CHROMA_PATH = Path("backend/chroma_data")

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_or_create_collection(
    name="customer_support"
)

model = None


def get_model():
    global model

    if model is None:
        model = TextEmbedding(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

    return model


def encode_texts(texts):
    embedding_model = get_model()
    return [embedding.tolist() for embedding in embedding_model.embed(texts)]


def add_chunks(chunks, filename):
    if not chunks:
        return 0

    embeddings = encode_texts(chunks)

    ids = [str(uuid.uuid4()) for _ in chunks]

    metadatas = [
        {
            "filename": filename,
            "chunk_index": index
        }
        for index in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def search_chunks(question, top_k=4, filename=None):
    total = collection.count()

    if total == 0:
        return {}

    query_embedding = encode_texts([question])

    search_filter = None

    if filename:
        search_filter = {"filename": filename}

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, total),
        where=search_filter
    )

    return results


def get_uploaded_documents():
    if collection.count() == 0:
        return []

    results = collection.get(include=["metadatas"])

    filenames = set()

    for metadata in results["metadatas"]:
        if metadata and metadata.get("filename"):
            filenames.add(metadata["filename"])

    return sorted(filenames)
