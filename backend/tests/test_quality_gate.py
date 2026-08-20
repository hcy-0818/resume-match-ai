"""Quality gates: empty parse results must fail instead of being matched."""

from app.schemas.resume import ResumeInfo


def test_has_content_rejects_empty(app):
    from app.services.resume_service import _has_content

    assert not _has_content(ResumeInfo(name=""))
    assert not _has_content(ResumeInfo(name="张三"))  # name alone is not enough
    assert _has_content(ResumeInfo(name="张三", skills=["Python"]))
    assert _has_content(ResumeInfo(name="张三", summary="热爱技术"))


def test_empty_parse_marks_resume_failed(client, monkeypatch):
    """A resume whose parse yields no content must end up failed."""
    import io

    import pymupdf as fitz

    from app.core import llm

    class EmptyStructuredOutput:
        def invoke(self, messages, **kwargs):
            return ResumeInfo(name="")

    class EmptyLLM:
        def with_structured_output(self, schema, **kwargs):
            return EmptyStructuredOutput()

        def invoke(self, messages, **kwargs):
            return type("Resp", (), {"content": ""})()

    monkeypatch.setattr(llm, "get_text_llm", lambda: EmptyLLM())
    monkeypatch.setattr(llm, "get_vision_llm", lambda: EmptyLLM())

    doc = fitz.open()
    page = doc.new_page()
    page.insert_text(
        (72, 72),
        "Random document content that is clearly not a resume at all",
    )
    data = doc.tobytes()

    response = client.post(
        "/api/resumes/upload",
        files={"file": ("not_a_resume.pdf", io.BytesIO(data), "application/pdf")},
    )
    assert response.status_code == 201
    resume_id = response.json()["id"]

    from tests.test_api import _wait_status

    detail = _wait_status(client, resume_id, "failed")
    assert "未能从文件中提取" in detail["error_message"]

    # Matching must be rejected with a clear error.
    match = client.post(f"/api/resumes/{resume_id}/match")
    assert match.status_code == 400
