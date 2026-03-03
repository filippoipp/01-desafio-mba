"""
Script de busca semântica.
Consulta o banco pgVector usando similarity_search_with_score(query, k=10).
"""

import os
import warnings

from dotenv import load_dotenv
from langchain_community.vectorstores.pgvector import PGVector

from src.ingest import (
    COLLECTION_NAME,
    CONNECTION_STRING,
    _get_embeddings,
)

load_dotenv()


def search(query: str, k: int = 10):
    """
    Vetoriza a pergunta e busca os k trechos mais relevantes no pgVector.
    Retorna lista de tuplas (Document, score).
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # suprime PGVector pending deprecation
        vectorstore = PGVector(
            connection_string=CONNECTION_STRING,
            embedding_function=_get_embeddings(),
            collection_name=COLLECTION_NAME,
            use_jsonb=True,
        )
    return vectorstore.similarity_search_with_score(query, k=k)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        q = " ".join(sys.argv[1:])
        for doc, score in search(q):
            print(f"[{score:.4f}] {doc.page_content[:200]}...")
    else:
        print("Uso: python -m src.search 'sua pergunta'")
