from unittest.mock import patch


def test_document_query_uses_authenticated_user_id(
    client,
    authenticate_user,
):
    authenticate_user(user_id=2)

    with patch(
        "api.query.rag_service.query_document",
        return_value={"answer": "Mocked answer"},
    ) as mocked_query:

        response = client.post(
            "/query/document",
            json={
                "filename": "test_document.pdf",
                "question": "What is the main topic?",
                "top_k": 5,
            },
        )

    assert response.status_code == 200

    mocked_query.assert_called_once_with(
        filename="test_document.pdf",
        question="What is the main topic?",
        top_k=5,
        user_id=2,
    )


def test_second_user_gets_own_user_id(
    client,
    authenticate_user,
):
    authenticate_user(user_id=3)

    with patch(
        "api.query.rag_service.query_document",
        return_value={"answer": "Mocked answer"},
    ) as mocked_query:

        response = client.post(
            "/query/document",
            json={
                "filename": "test_document.pdf",
                "question": "Summarize this document.",
                "top_k": 5,
            },
        )

    assert response.status_code == 200

    assert mocked_query.call_args.kwargs["user_id"] == 3
