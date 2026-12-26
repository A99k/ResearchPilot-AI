
import pytest


PROTECTED_ENDPOINTS = [
    ("POST", "/upload/pdf"),
    ("POST", "/upload/image"),
    ("GET", "/upload/pdfs"),
    ("GET", "/upload/images"),
    ("GET", "/upload/documents"),
    ("DELETE", "/upload/document/test.pdf"),
    ("GET", "/upload/statistics"),

    ("POST", "/query"),
    ("POST", "/query/document"),
    ("POST", "/query/retrieve"),

    ("POST", "/summarize"),
    ("POST", "/summarize/executive"),
    ("POST", "/summarize/key-findings"),
    ("POST", "/summarize/methodology"),
    ("POST", "/summarize/limitations"),
    ("POST", "/summarize/future-work"),
    ("POST", "/summarize/contribution"),
    ("POST", "/summarize/abstract"),
    ("POST", "/summarize/one-line"),
    ("POST", "/summarize/tldr"),
    ("POST", "/summarize/all"),

    ("POST", "/compare"),
    ("POST", "/compare/similarities"),
    ("POST", "/compare/differences"),
    ("POST", "/compare/methodology"),
    ("POST", "/compare/results"),
    ("POST", "/compare/advantages-limitations"),
    ("POST", "/compare/best-paper"),
    ("POST", "/compare/technical"),
    ("POST", "/compare/table"),
    ("POST", "/compare/all"),

    ("POST", "/notes"),
    ("POST", "/notes/short"),
    ("POST", "/notes/detailed"),
    ("POST", "/notes/flashcards"),
    ("POST", "/notes/interview"),
    ("POST", "/notes/viva"),
    ("POST", "/notes/mcq"),
    ("POST", "/notes/revision"),
    ("POST", "/notes/cheatsheet"),
    ("POST", "/notes/mindmap"),
    ("POST", "/notes/faq"),
    ("POST", "/notes/exam"),
    ("POST", "/notes/concept"),
    ("POST", "/notes/all"),
]


@pytest.mark.parametrize(
    "method,path",
    PROTECTED_ENDPOINTS,
)
def test_all_document_endpoints_require_authentication(
    client,
    method,
    path,
):
    if method == "GET":
        response = client.get(path)
    elif method == "DELETE":
        response = client.delete(path)
    else:
        response = client.post(path)

    assert response.status_code == 401, (
        f"{method} {path} returned "
        f"{response.status_code}, expected 401"
    )
