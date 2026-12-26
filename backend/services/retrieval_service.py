"""
User-scoped retrieval service.
"""

from typing import Dict, List, Optional

from langchain_core.documents import Document

from core.config import settings
from core.logger import logger
from vectorstore.chroma_manager import chroma_manager


class RetrievalService:
    """Handle user-isolated retrieval operations."""

    def __init__(self):
        self.vectorstore = chroma_manager

    def retrieve(
        self,
        query: str,
        user_id: int,
        top_k: Optional[int] = None,
    ) -> List[Document]:
        if top_k is None:
            top_k = settings.TOP_K

        logger.info("Semantic retrieval for user %s", user_id)

        return self.vectorstore.similarity_search(
            query=query,
            k=top_k,
            user_id=user_id,
        )

    def retrieve_with_scores(
        self,
        query: str,
        user_id: int,
        top_k: Optional[int] = None,
    ) -> List[Dict]:
        if top_k is None:
            top_k = settings.TOP_K

        results = self.vectorstore.similarity_search_with_score(
            query=query,
            k=top_k,
            user_id=user_id,
        )

        return [
            {
                "document": document,
                "content": document.page_content,
                "metadata": document.metadata,
                "score": float(score),
            }
            for document, score in results
        ]

    def retrieve_by_document(
        self,
        query: str,
        filename: str,
        user_id: int,
        top_k: Optional[int] = None,
    ) -> List[Document]:
        if top_k is None:
            top_k = settings.TOP_K

        return self.vectorstore.similarity_search_by_document(
            query=query,
            k=top_k,
            filename=filename,
            user_id=user_id,
        )

    def search_document(
        self,
        query: str,
        filename: str,
        user_id: int,
        top_k: Optional[int] = None,
    ) -> Dict:
        documents = self.retrieve_by_document(
            query=query,
            filename=filename,
            user_id=user_id,
            top_k=top_k,
        )

        return {
            "documents": documents,
            "context": self.build_context(documents),
        }

    def get_document(
        self,
        filename: str,
        user_id: int,
    ) -> List[Document]:
        return self.vectorstore.get_document_chunks(
            filename,
            user_id,
        )

    @staticmethod
    def build_context(documents: List[Document]) -> str:
        context = []

        for index, document in enumerate(documents, start=1):
            metadata = document.metadata

            context.append(
                f"""
==============================
Chunk {index}

Source : {metadata.get("source")}
Page : {metadata.get("page")}
Chunk : {metadata.get("chunk_index")}

Content

{document.page_content}
"""
            )

        return "\n".join(context)

    def get_document_context(
        self,
        filename: str,
        user_id: int,
    ) -> str:
        documents = self.get_document(filename, user_id)
        return self.build_context(documents)

    def retrieve_context(
        self,
        query: str,
        user_id: int,
        top_k: Optional[int] = None,
    ) -> str:
        documents = self.retrieve(query, user_id, top_k)
        return self.build_context(documents)

    def retrieve_context_with_sources(
        self,
        query: str,
        user_id: int,
        top_k: Optional[int] = None,
    ) -> Dict:
        documents = self.retrieve(query, user_id, top_k)

        return {
            "context": self.build_context(documents),
            "documents": documents,
        }

    @staticmethod
    def extract_sources(documents: List[Document]) -> List[Dict]:
        return [
            {
                "source": document.metadata.get("source"),
                "page": document.metadata.get("page"),
                "chunk": document.metadata.get("chunk_index"),
            }
            for document in documents
        ]


retrieval_service = RetrievalService()
