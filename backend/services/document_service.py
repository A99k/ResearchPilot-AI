"""
User-scoped document management service.
"""

from pathlib import Path
from typing import List

from fastapi import UploadFile
from langchain_core.documents import Document

from core.logger import logger
from utils.file_utils import file_manager
from vectorstore.chroma_manager import chroma_manager


class DocumentService:
    """Handle user-owned uploaded documents."""

    def __init__(self):
        self.file_manager = file_manager
        self.vectorstore = chroma_manager

    async def save_pdf(self, file: UploadFile, user_id: int) -> Path:
        logger.info("User %s uploading PDF: %s", user_id, file.filename)
        return await self.file_manager.save_pdf(file, user_id)

    async def save_image(self, file: UploadFile, user_id: int) -> Path:
        logger.info("User %s uploading image: %s", user_id, file.filename)
        return await self.file_manager.save_image(file, user_id)

    async def process_pdf(
        self,
        file: UploadFile,
        user_id: int,
    ) -> tuple[List[Document], str]:
        from services.pdf_service import PDFService

        saved_path = await self.save_pdf(file, user_id)
        pdf_service = PDFService()
        documents = pdf_service.process_pdf(saved_path, user_id)

        if documents:
            self.vectorstore.add_documents(documents)

        logger.info(
            "User %s stored PDF %s in ChromaDB.",
            user_id,
            saved_path.name,
        )
        return documents, saved_path.name

    async def process_image(
        self,
        file: UploadFile,
        user_id: int,
    ) -> tuple[List[Document], str]:
        from services.image_service import ImageService

        saved_path = await self.save_image(file, user_id)
        image_service = ImageService()
        documents = image_service.process_image(saved_path, user_id)

        if documents:
            self.vectorstore.add_documents(documents)

        logger.info(
            "User %s stored image %s in ChromaDB.",
            user_id,
            saved_path.name,
        )
        return documents, saved_path.name

    def list_uploaded_pdfs(self, user_id: int):
        return self.file_manager.list_uploaded_pdfs(user_id)

    def list_uploaded_images(self, user_id: int):
        return self.file_manager.list_uploaded_images(user_id)

    def delete_document(self, filename: str, user_id: int) -> dict:
        path = self.file_manager.get_uploaded_file_path(filename, user_id)

        if not path.is_file():
            raise ValueError("Document not found.")

        deleted_chunks = self.vectorstore.delete_document(
            filename,
            user_id,
        )
        deleted_file = self.file_manager.delete_file(path)

        logger.info(
            "User %s deleted %s (%s chunks).",
            user_id,
            filename,
            deleted_chunks,
        )

        return {
            "deleted_chunks": deleted_chunks,
            "deleted_file": deleted_file,
        }

    def list_vector_documents(self, user_id: int):
        return self.vectorstore.list_documents(user_id)

    def vector_statistics(self, user_id: int):
        return self.vectorstore.get_collection_statistics(user_id)


document_service = DocumentService()
