"""app/core/rag.py — LangChain Qdrant Vector Store & AWS Bedrock Titan Embeddings Integration"""

import os
from langchain_aws import BedrockEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from app.config import get_settings
from app.logging_config import get_logger

logger = get_logger(__name__)
settings = get_settings()


def get_vector_store() -> QdrantVectorStore:
    """Initializes and returns the LangChain Qdrant vector store using AWS Bedrock Titan embeddings."""
    embeddings = BedrockEmbeddings(
        model_id="amazon.titan-embed-text-v2:0",
        region_name=os.getenv("BEDROCK_REGION", "us-east-1")
    )

    client = QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key
    )

    # Ensure collection exists (Titan v2 default dimension size is 1024)
    collections = client.get_collections().collections
    collection_names = [c.name for c in collections]
    
    if settings.qdrant_collection_name not in collection_names:
        client.create_collection(
            collection_name=settings.qdrant_collection_name,
            vectors_config=VectorParams(size=1024, distance=Distance.COSINE)
        )
        logger.info("qdrant_collection_created_with_titan", collection=settings.qdrant_collection_name)

    return QdrantVectorStore(
        client=client,
        collection_name=settings.qdrant_collection_name,
        embedding=embeddings
    )


async def hybrid_corporate_search(query: str, k: int = 3) -> list[dict]:
    """Performs semantic similarity search across internal corporate playbooks and product catalogs."""
    try:
        vector_store = get_vector_store()
        docs = vector_store.similarity_search(query, k=k)
        
        return [
            {
                "source": doc.metadata.get("source", "internal_playbook"),
                "content": doc.page_content
            }
            for doc in docs
        ]
    except Exception as e:
        logger.exception("qdrant_rag_search_failed", error=str(e))
        return []
