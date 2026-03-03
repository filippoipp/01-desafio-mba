"""
Script de ingestão do PDF.
Lê o arquivo PDF e salva as informações no PostgreSQL com pgVector.

Requisitos:
- Chunks de 1000 caracteres com overlap de 150.
- Cada chunk convertido em embedding.
- Vetores armazenados no PostgreSQL com pgVector.
"""

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv não instalado; use variáveis de ambiente do sistema

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores.pgvector import PGVector
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Constantes da ingestão (requisitos)
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
COLLECTION_NAME = "document_chunks"
PDF_PATH = Path(__file__).resolve().parent.parent / "document.pdf"
CONNECTION_STRING = os.getenv(
    "POSTGRES_CONNECTION_STRING",
    "postgresql://postgres:postgres@localhost:5432/langchain_db",
)


# Modelos de embeddings por provedor
OPENAI_EMBEDDING_MODEL = "text-embedding-3-small"
GEMINI_EMBEDDING_MODEL = "models/embedding-001"


def _get_embeddings():
    """Retorna o modelo de embeddings conforme variáveis de ambiente."""
    if os.getenv("OPENAI_API_KEY"):
        return OpenAIEmbeddings(model=OPENAI_EMBEDDING_MODEL)
    if os.getenv("GOOGLE_API_KEY"):
        return GoogleGenerativeAIEmbeddings(model=GEMINI_EMBEDDING_MODEL)
    raise ValueError(
        "Defina OPENAI_API_KEY ou GOOGLE_API_KEY no arquivo .env"
    )


def main():
    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo PDF não encontrado: {PDF_PATH}. "
            "Coloque o document.pdf na raiz do projeto."
        )

    print("Carregando PDF...")
    loader = PyPDFLoader(str(PDF_PATH))
    documents = loader.load()

    print("Dividindo em chunks (1000 caracteres, overlap 150)...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    print(f"Total de chunks: {len(chunks)}")

    embeddings = _get_embeddings()
    print("Gerando embeddings e armazenando no PostgreSQL (pgVector)...")

    PGVector.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        connection_string=CONNECTION_STRING,
        use_jsonb=True,
    )

    print("Ingestão concluída com sucesso.")


if __name__ == "__main__":
    main()
