
import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path
import uuid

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
        model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )

    return model


def add_chunks(chunks, filename):
    if not chunks:
        return 0

    embedding_model = get_model()

    embeddings = embedding_model.encode(
        chunks
    ).tolist()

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
    if collection.count() == 0:
        return {}

    embedding_model = get_model()

    query_embedding = embedding_model.encode(
        [question]
    ).tolist()

    search_filter = None

    if filename:
        search_filter = {
            "filename": filename
        }

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, collection.count()),
        where=search_filter
    )

    return results


def get_uploaded_documents():
    if collection.count() == 0:
        return []

    results = collection.get(
        include=["metadatas"]
    )

    filenames = set()

    for metadata in results["metadatas"]:
        if metadata and metadata.get("filename"):
            filenames.add(metadata["filename"])

    return sorted(filenames)
