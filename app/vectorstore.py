import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from .config import settings
from .utils import ensure_dir


def get_collection():
    ensure_dir(settings.VECTOR_DIR)

    client = chromadb.PersistentClient(
        path=settings.VECTOR_DIR,
        settings=ChromaSettings(anonymized_telemetry=False),
    )

    embed_fn = SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    collection = client.get_or_create_collection(
        name=settings.COLLECTION_NAME,
        embedding_function=embed_fn,
    )
    return collection