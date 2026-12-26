import pytest
from unittest.mock import Mock

from services.document_service import document_service


def test_user_can_delete_own_document(
    tmp_path,
    monkeypatch,
):
    filename = "own_document.pdf"
    user_id = 3

    user_directory = tmp_path / str(user_id) / "pdfs"
    user_directory.mkdir(parents=True)

    document = user_directory / filename
    document.write_bytes(b"Temporary test document")

    monkeypatch.setattr(
        document_service.file_manager,
        "upload_root",
        tmp_path,
    )

    mocked_vector_delete = Mock(return_value=5)
    monkeypatch.setattr(
        document_service.vectorstore,
        "delete_document",
        mocked_vector_delete,
    )

    result = document_service.delete_document(
        filename,
        user_id,
    )

    assert result == {
        "deleted_chunks": 5,
        "deleted_file": True,
    }

    assert not document.exists()

    mocked_vector_delete.assert_called_once_with(
        filename,
        user_id,
    )

def test_user_cannot_delete_another_users_document(
    tmp_path,
    monkeypatch,
):
    filename = "private_document.pdf"

    # Create a temporary document owned by User 3.
    user3_directory = tmp_path / "3" / "pdfs"
    user3_directory.mkdir(parents=True)

    user3_file = user3_directory / filename
    user3_file.write_bytes(b"Temporary test document")

    # Redirect file storage to the temporary directory.
    monkeypatch.setattr(
        document_service.file_manager,
        "upload_root",
        tmp_path,
    )

    # Monitor vector deletion.
    mocked_vector_delete = Mock()
    monkeypatch.setattr(
        document_service.vectorstore,
        "delete_document",
        mocked_vector_delete,
    )

    # User 2 attempts to delete User 3's document.
    with pytest.raises(ValueError, match="Document not found"):
        document_service.delete_document(
            filename,
            user_id=2,
        )

    # User 3's physical file must remain untouched.
    assert user3_file.exists()

    # No ChromaDB deletion should have occurred.
    mocked_vector_delete.assert_not_called()
