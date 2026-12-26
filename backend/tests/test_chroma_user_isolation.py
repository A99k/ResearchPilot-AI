import pytest
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings.fake import DeterministicFakeEmbedding

from vectorstore.chroma_manager import ChromaManager


@pytest.mark.parametrize(
    "metadata",
    [
        {},
        {"user_id": None},
        {"user_id": 0},
        {"user_id": -1},
        {"user_id": "2"},
        {"user_id": 2.5},
        {"user_id": True},
    ],
)

def test_add_documents_rejects_invalid_user_metadata(metadata):
    manager = ChromaManager()

    document = Document(
        page_content="Temporary test content",
        metadata=metadata,
    )

    with pytest.raises(
        ValueError,
        match="Every chunk must contain a valid user_id",
    ):
        manager.add_documents([document])


def test_add_documents_accepts_valid_user_metadata():
    manager = ChromaManager()

    document = Document(
        page_content="Temporary test content",
        metadata={"user_id": 2},
    )

    # Empty document lists are not needed here; use a mock vectorstore.
    from unittest.mock import Mock

    manager.vectorstore = Mock()

    manager.add_documents([document])

    manager.vectorstore.add_documents.assert_called_once_with([document])


@pytest.mark.parametrize(
    "user_id",
    [
        0,
        -1,
        -100,
        "2",
        None,
        2.5,
        True,
    ],
)
def test_invalid_user_ids_are_rejected(user_id):
    with pytest.raises(ValueError, match="Invalid user ID"):
        ChromaManager._user_filter(user_id)


def test_valid_user_id_is_accepted():
    result = ChromaManager._user_filter(2)

    assert result == {"user_id": 2}

def test_chroma_user_isolation(tmp_path):
    # Create an independent temporary ChromaDB collection.
    manager = ChromaManager()
    manager.vectorstore = Chroma(
        collection_name="test_user_isolation",
        persist_directory=str(tmp_path / "chroma_test"),
        embedding_function=DeterministicFakeEmbedding(size=32),
    )

    try:
        # Insert synthetic documents for two different users.
        manager.add_documents([
            Document(
                page_content="Research about machine learning algorithms.",
                metadata={
                    "source": "user2_paper.pdf",
                    "user_id": 2,
                },
            ),
            Document(
                page_content="Research about database management systems.",
                metadata={
                    "source": "user3_paper.pdf",
                    "user_id": 3,
                },
            ),
        ])

        # Each user should see only their own documents.
        assert manager.list_documents(2) == ["user2_paper.pdf"]
        assert manager.list_documents(3) == ["user3_paper.pdf"]

        # Each user should retrieve only their own chunks.
        user2_results = manager.similarity_search(
            query="research",
            k=10,
            user_id=2,
        )

        user3_results = manager.similarity_search(
            query="research",
            k=10,
            user_id=3,
        )

        assert user2_results
        assert user3_results

        assert all(
            doc.metadata["user_id"] == 2
            for doc in user2_results
        )

        assert all(
            doc.metadata["user_id"] == 3
            for doc in user3_results
        )

        # User 2 cannot retrieve User 3's document.
        assert manager.get_document_chunks(
            "user3_paper.pdf",
            user_id=2,
        ) == []

        assert manager.document_exists(
            "user3_paper.pdf",
            user_id=2,
        ) is False

        # User 2 cannot delete User 3's chunks.
        deleted = manager.delete_document(
            "user3_paper.pdf",
            user_id=2,
        )

        assert deleted == 0

        # User 3's document must still exist.
        assert manager.document_exists(
            "user3_paper.pdf",
            user_id=3,
        ) is True

        # User 2 can delete their own document.
        deleted = manager.delete_document(
            "user2_paper.pdf",
            user_id=2,
        )

        assert deleted == 1

        assert manager.list_documents(2) == []
        assert manager.list_documents(3) == ["user3_paper.pdf"]

        assert manager.total_chunks(2) == 0
        assert manager.total_chunks(3) == 1

    finally:
        # Close the temporary ChromaDB client.
        manager.vectorstore = None

def test_same_filename_is_isolated_between_users(tmp_path):
    manager = ChromaManager()

    manager.vectorstore = Chroma(
        collection_name="test_duplicate_filenames",
        persist_directory=str(tmp_path / "duplicate_test"),
        embedding_function=DeterministicFakeEmbedding(size=32),
    )

    try:
        filename = "research.pdf"

        manager.add_documents([
            Document(
                page_content="User 2 research about machine learning.",
                metadata={
                    "source": filename,
                    "user_id": 2,
                },
            ),
            Document(
                page_content="User 3 research about cybersecurity.",
                metadata={
                    "source": filename,
                    "user_id": 3,
                },
            ),
        ])

        user2_chunks = manager.get_document_chunks(filename, 2)
        user3_chunks = manager.get_document_chunks(filename, 3)

        assert len(user2_chunks) == 1
        assert len(user3_chunks) == 1

        assert user2_chunks[0].metadata["user_id"] == 2
        assert user3_chunks[0].metadata["user_id"] == 3

        assert manager.document_exists(filename, 2)
        assert manager.document_exists(filename, 3)

        # Deleting User 2's document must preserve User 3's.
        assert manager.delete_document(filename, 2) == 1

        assert not manager.document_exists(filename, 2)
        assert manager.document_exists(filename, 3)

    finally:
        manager.vectorstore = None
