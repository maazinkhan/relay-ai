import chromadb

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from app.config import settings
from app.rag.paths import (
    KNOWLEDGE_BASE_PATH,
    CHROMA_DB_PATH,
    COLLECTION_NAME,
)


def load_documents():
    documents = []

    for file_path in KNOWLEDGE_BASE_PATH.glob("*.md"):
        content = file_path.read_text(encoding="utf-8")

        documents.append({
            "content": content,
            "source": file_path.name,
        })

    if not documents:
        raise ValueError("No knowledge base documents found.")

    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
    )

    chunks = []

    for document in documents:
        split_texts = splitter.split_text(document["content"])

        for chunk in split_texts:
            chunks.append({
                "content": chunk,
                "source": document["source"],
            })

    if not chunks:
        raise ValueError("No document chunks were generated.")

    return chunks


def create_vector_store(chunks):
    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=settings.OPENAI_API_KEY,
    )

    # Remove the previous collection before a full rebuild.
    client = chromadb.PersistentClient(
        path=str(CHROMA_DB_PATH)
    )

    for collection in client.list_collections():
        name = collection if isinstance(collection, str) else collection.name

        if name == COLLECTION_NAME:
            client.delete_collection(name=COLLECTION_NAME)
            break

    vector_store = Chroma.from_texts(
        texts=[chunk["content"] for chunk in chunks],
        embedding=embeddings,
        metadatas=[
            {"source": chunk["source"]}
            for chunk in chunks
        ],
        persist_directory=str(CHROMA_DB_PATH),
        collection_name=COLLECTION_NAME,
    )

    return vector_store