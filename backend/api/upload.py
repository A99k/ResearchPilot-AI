"""
File: backend/api/upload.py
"""

from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
)

from api.deps.auth import get_current_user
from core.logger import logger
from models.user import User
from models.response_models import GenericResponse
from services.document_service import document_service

router = APIRouter(
    prefix="/upload",
    tags=["Upload"],
)


# ============================================================================
# Upload PDF(s)
# ============================================================================

@router.post(
    "/pdf",
    response_model=GenericResponse,
)
async def upload_pdfs(
    files: Annotated[list[UploadFile], File(...)],
    current_user: User = Depends(get_current_user),
):
    """
    Upload one or more PDF documents.
    """

    uploaded_files = []

    total_chunks = 0

    try:

        for file in files:

            documents, saved_filename = await document_service.process_pdf(
                file, current_user.id
            )

            uploaded_files.append(saved_filename)

            total_chunks += len(documents)

        logger.info(
            f"{len(uploaded_files)} PDF(s) uploaded successfully."
        )

        return GenericResponse(
            success=True,
            message="PDF(s) uploaded successfully.",
            data={
                "uploaded_files": uploaded_files,
                "documents_uploaded": len(
                    uploaded_files
                ),
                "chunks_created": total_chunks,
                "vector_documents": document_service.list_vector_documents(current_user.id),
                "statistics": document_service.vector_statistics(current_user.id),
            },
        )

    except Exception as error:

        logger.exception(error)

        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


# ============================================================================
# Upload Image(s)
# ============================================================================

@router.post(
    "/image",
    response_model=GenericResponse,
)
async def upload_images(
    files: Annotated[list[UploadFile], File(...)],
    current_user: User = Depends(get_current_user),
):
    """
    Upload one or more images.
    """

    uploaded_files = []

    total_chunks = 0

    try:

        for file in files:

            documents, saved_filename = await document_service.process_image(
                file, current_user.id
            )

            uploaded_files.append(saved_filename)

            total_chunks += len(
                documents
            )

        logger.info(
            f"{len(uploaded_files)} image(s) uploaded successfully."
        )

        return GenericResponse(
            success=True,
            message="Image(s) uploaded successfully.",
            data={
                "uploaded_files": uploaded_files,
                "documents_uploaded": len(
                    uploaded_files
                ),
                "chunks_created": total_chunks,
                "vector_documents": document_service.list_vector_documents(current_user.id),
                "statistics": document_service.vector_statistics(current_user.id),
            },
        )

    except Exception as error:

        logger.exception(error)

        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


# ============================================================================
# Uploaded PDFs
# ============================================================================

@router.get(
    "/pdfs",
    response_model=GenericResponse,
)
async def list_uploaded_pdfs(
    current_user: User = Depends(get_current_user),
):
    """
    List uploaded PDF documents.
    """

    return GenericResponse(
        success=True,
        message="Uploaded PDFs.",
        data={
            "documents": document_service.list_uploaded_pdfs(current_user.id),
        },
    )


# ============================================================================
# Uploaded Images
# ============================================================================

@router.get(
    "/images",
    response_model=GenericResponse,
)
async def list_uploaded_images(
    current_user: User = Depends(get_current_user),
):
    """
    List uploaded images.
    """

    return GenericResponse(
        success=True,
        message="Uploaded Images.",
        data={
            "images": document_service.list_uploaded_images(current_user.id),
        },
    )


# ============================================================================
# Vector Database Documents
# ============================================================================

@router.get(
    "/documents",
    response_model=GenericResponse,
)
async def list_vector_documents(
    current_user: User = Depends(get_current_user),
):
    """
    List documents stored in ChromaDB.
    """

    return GenericResponse(
        success=True,
        message="Indexed documents.",
        data={
            "documents": document_service.list_vector_documents(current_user.id),
        },
    )


# ============================================================================
# Delete Document
# ============================================================================

@router.delete(
    "/document/{filename}",
    response_model=GenericResponse,
)
async def delete_document(
    filename: str,
    current_user: User = Depends(get_current_user),
):
    """
    Delete a document from ChromaDB and backend upload storage.
    """

    try:

        deletion = document_service.delete_document(
            filename, current_user.id
        )

        message = (
            f"{filename} deleted from the index and backend storage."
            if deletion["deleted_file"]
            else f"{filename} removed from the index; its uploaded file was already missing."
        )

        return GenericResponse(
            success=True,
            message=message,
            data={
                "deleted_chunks": deletion["deleted_chunks"],
                "deleted_file": deletion["deleted_file"],
                "remaining_documents": document_service.list_vector_documents(current_user.id),
            },
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:

        logger.exception(error)

        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


# ============================================================================
# Vector Database Statistics
# ============================================================================

@router.get(
    "/statistics",
    response_model=GenericResponse,
)
async def vector_statistics(
    current_user: User = Depends(get_current_user),
):
    """
    Returns ChromaDB statistics.
    """

    return GenericResponse(
        success=True,
        message="Vector database statistics.",
        data=document_service.vector_statistics(current_user.id),
    )
