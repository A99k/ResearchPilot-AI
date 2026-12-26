
from unittest.mock import patch


def test_summarization_uses_authenticated_user_id(
    client,
    authenticate_user,
):
    authenticate_user(user_id=2)

    with patch(
        "api.summarize.summarization_service.summarize",
        return_value={"summary": "Mock summary"},
    ) as mocked:

        response = client.post(
            "/summarize",
            json={"filename": "test_document.pdf"},
        )

    assert response.status_code == 200
    mocked.assert_called_once_with(
        filename="test_document.pdf",
        user_id=2,
    )


def test_notes_use_authenticated_user_id(
    client,
    authenticate_user,
):
    authenticate_user(user_id=3)

    with patch(
        "api.notes.notes_service.generate_by_type",
        return_value={"notes": "Mock notes"},
    ) as mocked:

        response = client.post(
            "/notes",
            json={
                "filename": "test_document.pdf",
                "note_type": "detailed",
            },
        )

    assert response.status_code == 200
    mocked.assert_called_once_with(
        filename="test_document.pdf",
        note_type="detailed",
        user_id=3,
    )


def test_comparison_uses_same_authenticated_user_id(
    client,
    authenticate_user,
):
    authenticate_user(user_id=2)

    with patch(
        "api.compare.compare_service.compare",
        return_value={"comparison": "Mock comparison"},
    ) as mocked:

        response = client.post(
            "/compare",
            json={
                "document_1": "paper_one.pdf",
                "document_2": "paper_two.pdf",
            },
        )

    assert response.status_code == 200
    mocked.assert_called_once_with(
        document_1="paper_one.pdf",
        document_2="paper_two.pdf",
        user_id=2,
    )


def test_document_deletion_uses_authenticated_user_id(
    client,
    authenticate_user,
):
    authenticate_user(user_id=3)

    with (
        patch(
            "api.upload.document_service.delete_document",
            return_value={
                "deleted_file": True,
                "deleted_chunks": 5,
            },
        ) as mocked_delete,
        patch(
            "api.upload.document_service.list_vector_documents",
            return_value=[],
        ),
    ):

        response = client.delete(
            "/upload/document/test_document.pdf"
        )

    assert response.status_code == 200
    mocked_delete.assert_called_once_with(
        "test_document.pdf",
        3,
    )
