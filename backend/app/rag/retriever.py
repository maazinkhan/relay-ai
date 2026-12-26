from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from app.config import settings
from app.rag.paths import CHROMA_DB_PATH, COLLECTION_NAME


def get_vector_store():
    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=settings.OPENAI_API_KEY,
    )

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DB_PATH),
    )


def retrieve_policy(query: str, k: int = 3):
    vector_store = get_vector_store()
    return vector_store.similarity_search(query, k=k)