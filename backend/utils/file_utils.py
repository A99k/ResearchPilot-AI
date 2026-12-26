"""
File: backend/utils/file_utils.py

User-isolated file management for uploaded PDFs and images.
"""

from pathlib import Path
from uuid import uuid4
from typing import List

from fastapi import UploadFile

from core.config import settings
from core.constants import (
    SUPPORTED_PDF_EXTENSIONS,
    SUPPORTED_IMAGE_EXTENSIONS,
)
from core.logger import logger


class FileManager:
    """Manage uploads in separate directories for each user."""

    def __init__(self) -> None:
        self.upload_root = Path(settings.UPLOAD_PDF_DIR).parent / "users"
        self.processed_dir = Path(settings.PROCESSED_DATA_DIR)
        self.temp_dir = Path(settings.TEMP_DIR)

        self.create_directories()

    def create_directories(self) -> None:
        self.upload_root.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def get_extension(filename: str) -> str:
        return Path(filename).suffix.lower()

    def validate_pdf(self, filename: str) -> bool:
        return self.get_extension(filename) in SUPPORTED_PDF_EXTENSIONS

    def validate_image(self, filename: str) -> bool:
        return self.get_extension(filename) in SUPPORTED_IMAGE_EXTENSIONS

    @staticmethod
    def generate_unique_filename(filename: str) -> str:
        safe_name = Path(filename).name
        return f"{uuid4().hex[:8]}_{safe_name}"

    def _user_directory(self, user_id: int, file_type: str) -> Path:
        if type(user_id) is not int or user_id <= 0:
            raise ValueError("Invalid user ID.")

        if file_type not in {"pdfs", "images"}:
            raise ValueError("Invalid upload directory.")

        user_root = self.upload_root / str(user_id)
        directory = user_root / file_type

        # Reject symlinked user or upload directories.
        if user_root.is_symlink() or directory.is_symlink():
            raise ValueError("Invalid upload directory.")

        user_root.mkdir(parents=True, exist_ok=True)
        directory.mkdir(exist_ok=True)

        # Verify both resolved directories remain inside upload_root.
        resolved_root = self.upload_root.resolve()
        resolved_user_root = user_root.resolve()
        resolved_directory = directory.resolve()

        if (
            resolved_user_root.parent != resolved_root
            or resolved_directory.parent != resolved_user_root
        ):
            raise ValueError("Invalid upload directory.")

        return directory
    async def _save_file(
        self,
        file: UploadFile,
        user_id: int,
        file_type: str,
    ) -> Path:
        if not file.filename:
            raise ValueError("Filename is required.")

        original_name = Path(file.filename).name

        if file_type == "pdfs" and not self.validate_pdf(original_name):
            raise ValueError("Unsupported PDF file.")

        if file_type == "images" and not self.validate_image(original_name):
            raise ValueError("Unsupported image file.")

        directory = self._user_directory(user_id, file_type)
        filename = self.generate_unique_filename(original_name)
        destination = directory / filename

        contents = await file.read()
        destination.write_bytes(contents)

        logger.info("User %s uploaded file: %s", user_id, destination.name)
        return destination

    async def save_pdf(self, file: UploadFile, user_id: int) -> Path:
        return await self._save_file(file, user_id, "pdfs")

    async def save_image(self, file: UploadFile, user_id: int) -> Path:
        return await self._save_file(file, user_id, "images")

    def get_uploaded_file_path(self, filename: str, user_id: int) -> Path:
        if (
            not filename
            or filename in {".", ".."}
            or "/" in filename
            or "\\" in filename
        ):
            raise ValueError("Invalid document filename.")

        extension = self.get_extension(filename)

        if extension in SUPPORTED_PDF_EXTENSIONS:
            file_type = "pdfs"
        elif extension in SUPPORTED_IMAGE_EXTENSIONS:
            file_type = "images"
        else:
            raise ValueError("Unsupported document file type.")

        directory = self._user_directory(user_id, file_type)
        path = directory / filename

        if path.resolve().parent != directory.resolve():
            raise ValueError("Invalid document filename.")

        return path

    def list_uploaded_pdfs(self, user_id: int) -> List[str]:
        directory = self._user_directory(user_id, "pdfs")
        return sorted(file.name for file in directory.glob("*.pdf"))

    def list_uploaded_images(self, user_id: int) -> List[str]:
        directory = self._user_directory(user_id, "images")
        extensions = ("*.png", "*.jpg", "*.jpeg", "*.bmp", "*.tiff")

        images = []
        for extension in extensions:
            images.extend(directory.glob(extension))

        return sorted(image.name for image in images)

    @staticmethod
    def delete_file(filepath: Path) -> bool:
        if filepath.is_file():
            filepath.unlink()
            logger.info("Deleted uploaded file: %s", filepath)
            return True

        return False


file_manager = FileManager()
