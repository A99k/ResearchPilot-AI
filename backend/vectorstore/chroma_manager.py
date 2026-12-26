"""
User-scoped ChromaDB manager.
"""

from typing import Dict, List

from langchain_chroma import Chroma
from langchain_core.documents import Document

from core.config import settings
from core.logger import logger
from services.embedding_service import embedding_service


class ChromaManager:

    COLLECTION_NAME = "multimodal_rag"

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.vectorstore = None
        return cls._instance

    def _initialize(self):
        if self.vectorstore is None:
            logger.info("Initializing ChromaDB...")
            self.vectorstore = Chroma(
                collection_name=self.COLLECTION_NAME,
                persist_directory=settings.CHROMA_DB_PATH,
                embedding_function=embedding_service.get_embedding_function(),
            )
            logger.info("ChromaDB initialized successfully.")

    @staticmethod
    def _user_filter(user_id: int) -> dict:
        if type(user_id) is not int or user_id <= 0:
            raise ValueError("Invalid user ID.")
        return {"user_id": user_id}

    @classmethod
    def _document_filter(cls, filename: str, user_id: int) -> dict:
        if not filename or filename in {".", ".."} or "/" in filename or "\\" in filename:
            raise ValueError("Invalid document filename.")

        return {
            "$and": [
                {"source": filename},
                cls._user_filter(user_id),
            ]
        }

    def add_documents(self, documents: List[Document]):
        self._initialize()

        if documents:
            for document in documents:
                if (
                    type(document.metadata.get("user_id")) is not int
                    or document.metadata["user_id"] <= 0
                ):
                    raise ValueError("Every chunk must contain a valid user_id.")

            self.vectorstore.add_documents(documents)

    def similarity_search(self, query: str, k: int, user_id: int):
        self._initialize()
        return self.vectorstore.similarity_search(
            query=query,
            k=k,
            filter=self._user_filter(user_id),
        )

    def similarity_search_with_score(self, query: str, k: int, user_id: int):
        self._initialize()
        return self.vectorstore.similarity_search_with_score(
            query=query,
            k=k,
            filter=self._user_filter(user_id),
        )

    def similarity_search_by_document(
        self,
        query: str,
        k: int,
        filename: str,
        user_id: int,
    ):
        self._initialize()

        return self.vectorstore.similarity_search(
            query=query,
            k=k,
            filter=self._document_filter(filename, user_id),
        )


    def get_document_chunks(self, filename: str, user_id: int):
        self._initialize()

        results = self.vectorstore.get(
            where=self._document_filter(filename, user_id),
            include=["documents", "metadatas"],
        )

        return [
            Document(page_content=text, metadata=metadata)
            for text, metadata in zip(
                results.get("documents", []),
                results.get("metadatas", []),
            )
        ]

    def list_documents(self, user_id: int):
        self._initialize()

        results = self.vectorstore.get(
            where=self._user_filter(user_id),
            include=["metadatas"],
        )

        names = {
            metadata.get("source", "Unknown")
            for metadata in results.get("metadatas", [])
            if metadata
        }

        return sorted(names)

    def delete_document(self, filename: str, user_id: int):
        self._initialize()

        ids = self.vectorstore.get(
            where=self._document_filter(filename, user_id),
        ).get("ids", [])

        if ids:
            self.vectorstore.delete(ids=ids)

        return len(ids)

    def document_exists(self, filename: str, user_id: int):
        self._initialize()

        ids = self.vectorstore.get(
            where=self._document_filter(filename, user_id),
        ).get("ids", [])

        return bool(ids)

    def total_chunks(self, user_id: int):
        self._initialize()

        return len(
            self.vectorstore.get(
                where=self._user_filter(user_id),
            ).get("ids", [])
        )

    def clear_collection(self):
        """Administrative operation; never expose through user APIs."""
        self._initialize()

        ids = self.vectorstore.get().get("ids", [])
        if ids:
            self.vectorstore.delete(ids=ids)

    def get_collection_statistics(self, user_id: int) -> Dict:
        return {
            "collection_name": self.COLLECTION_NAME,
            "total_documents": len(self.list_documents(user_id)),
            "total_chunks": self.total_chunks(user_id),
        }


chroma_manager = ChromaManager()
