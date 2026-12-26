
import pytest

from utils.file_utils import FileManager


@pytest.fixture
def file_manager(tmp_path):
    manager = FileManager()
    manager.upload_root = tmp_path
    return manager


@pytest.mark.parametrize(
    "filename",
    [
        "../secret.pdf",
        "../../data/private.pdf",
        "/etc/passwd.pdf",
        "..\\secret.pdf",
        "",
        ".",
        "..",
    ],
)
def test_path_traversal_filenames_are_rejected(
    file_manager,
    filename,
):
    with pytest.raises(ValueError):
        file_manager.get_uploaded_file_path(
            filename,
            user_id=2,
        )


def test_user_file_path_stays_inside_own_directory(
    file_manager,
):
    path = file_manager.get_uploaded_file_path(
        "research.pdf",
        user_id=2,
    )

    assert path.parent == file_manager.upload_root / "2" / "pdfs"


def test_different_users_have_different_file_directories(
    file_manager,
):
    user2_path = file_manager.get_uploaded_file_path(
        "research.pdf",
        user_id=2,
    )

    user3_path = file_manager.get_uploaded_file_path(
        "research.pdf",
        user_id=3,
    )

    assert user2_path != user3_path
    assert user2_path.parent != user3_path.parent

def test_symlink_cannot_access_another_users_file(
    file_manager,
):
    filename = "linked_document.pdf"

    # Create a real file belonging to User 3.
    user3_directory = (
        file_manager.upload_root / "3" / "pdfs"
    )
    user3_directory.mkdir(parents=True)

    user3_file = user3_directory / "private.pdf"
    user3_file.write_bytes(b"Private User 3 document")

    # Create a symlink inside User 2's directory.
    user2_directory = (
        file_manager.upload_root / "2" / "pdfs"
    )
    user2_directory.mkdir(parents=True)

    symlink = user2_directory / filename
    symlink.symlink_to(user3_file)

    # User 2 must not resolve User 3's file.
    with pytest.raises(
        ValueError,
        match="Invalid document filename",
    ):
        file_manager.get_uploaded_file_path(
            filename,
            user_id=2,
        )

    # Original file must remain untouched.
    assert user3_file.exists()
    assert user3_file.read_bytes() == b"Private User 3 document"

def test_user_directory_symlink_cannot_access_another_users_files(
    file_manager,
):
    # Create User 3's actual directory and private file.
    user3_directory = (
        file_manager.upload_root / "3" / "pdfs"
    )
    user3_directory.mkdir(parents=True)

    private_file = user3_directory / "private.pdf"
    private_file.write_bytes(b"User 3 private data")

    # Replace User 2's pdfs directory with a symlink.
    user2_directory = file_manager.upload_root / "2"
    user2_directory.mkdir(parents=True)

    user2_pdfs = user2_directory / "pdfs"
    user2_pdfs.symlink_to(user3_directory, target_is_directory=True)

    # User 2 must not resolve User 3's file.
    with pytest.raises(ValueError):
        file_manager.get_uploaded_file_path(
            "private.pdf",
            user_id=2,
        )

    assert private_file.exists()
    assert private_file.read_bytes() == b"User 3 private data"
