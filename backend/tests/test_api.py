"""End-to-end API tests: upload -> parse -> match, plus job management."""

import io
import json
import time

import pymupdf as fitz


def _make_pdf() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    lines = [
        "Python Developer Resume",
        "Skills: Python, FastAPI, MySQL",
        "Experience: 4 years backend development",
        "Education: Bachelor of Computer Science",
    ]
    page.insert_text((72, 72), "\n".join(lines))
    return doc.tobytes()


def _upload(client) -> dict:
    response = client.post(
        "/api/resumes/upload",
        files={"file": ("resume.pdf", _make_pdf(), "application/pdf")},
    )
    assert response.status_code == 201, response.text
    return response.json()


def _wait_status(client, resume_id: int, expected: str) -> dict:
    """Poll the resume until the background task reaches the expected status."""
    for _ in range(50):
        detail = client.get(f"/api/resumes/{resume_id}").json()
        if detail["status"] == expected:
            return detail
        time.sleep(0.1)
    raise AssertionError(f"status stuck at {detail['status']}: {detail}")


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_upload_parse_and_match_flow(client):
    # The upload response is serialized before background parsing finishes.
    resume = _upload(client)
    assert resume["status"] == "processing"

    detail = _wait_status(client, resume["id"], "done")
    assert detail["status"] == "done"
    parsed = detail["parsed"]
    assert parsed["name"] == "张三"
    assert parsed["phone"] == "138****8000"  # masked
    assert parsed["email"] == "zh***@example.com"  # masked
    assert "Python" in parsed["skills"]
    assert detail["raw_text"] is None  # never exposed

    # Seed data provides the job pool.
    start = client.post(f"/api/resumes/{resume['id']}/match")
    assert start.status_code == 200

    matches = client.get(f"/api/resumes/{resume['id']}/matches").json()
    assert len(matches) == 10  # match_top_k covers all seed jobs
    scores = [m["score"] for m in matches]
    assert scores == sorted(scores, reverse=True)
    assert matches[0]["job_title"] == "Python 后端开发工程师"

    # Deletion cascades to match records.
    assert client.delete(f"/api/resumes/{resume['id']}").status_code == 200
    assert client.get(f"/api/resumes/{resume['id']}").status_code == 404


def test_upload_rejects_bad_extension(client):
    response = client.post(
        "/api/resumes/upload",
        files={"file": ("resume.exe", b"x", "application/octet-stream")},
    )
    assert response.status_code == 400


def test_upload_rejects_empty_file(client):
    response = client.post(
        "/api/resumes/upload",
        files={"file": ("resume.pdf", b"", "application/pdf")},
    )
    assert response.status_code == 400


def test_job_crud(client):
    created = client.post(
        "/api/jobs",
        json={"title": "测试岗位", "description": "测试描述", "requirements": "熟悉 Python"},
    )
    assert created.status_code == 201
    job = created.json()

    updated = client.put(
        f"/api/jobs/{job['id']}", json={"title": "更新后的岗位"}
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "更新后的岗位"

    listed = client.get("/api/jobs").json()
    assert any(item["id"] == job["id"] for item in listed)

    assert client.delete(f"/api/jobs/{job['id']}").status_code == 204
    assert client.get(f"/api/jobs/{job['id']}").status_code == 404


def test_job_import_json(client):
    payload = json.dumps(
        [
            {"title": "导入岗位A", "description": "职责A", "requirements": "要求A"},
            {"title": "", "description": "无效行"},
            {"title": "导入岗位B", "description": "职责B"},
        ],
        ensure_ascii=False,
    ).encode("utf-8")
    response = client.post(
        "/api/jobs/import",
        files={"file": ("jobs.json", io.BytesIO(payload), "application/json")},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["imported"] == 2
    assert result["failed"] == 1
    assert any("缺少 title" in error for error in result["errors"])


def test_job_import_rejects_bad_format(client):
    response = client.post(
        "/api/jobs/import",
        files={"file": ("jobs.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 400


def test_match_requires_parsed_resume(client):
    # A resume that fails to parse cannot be matched.
    response = client.post(
        "/api/resumes/upload",
        files={"file": ("bad.pdf", b"not a real pdf", "application/pdf")},
    )
    assert response.status_code == 201
    resume_id = response.json()["id"]

    detail = _wait_status(client, resume_id, "failed")
    assert detail["status"] == "failed"  # parse failure persisted
    assert detail["error_message"]

    match = client.post(f"/api/resumes/{resume_id}/match")
    assert match.status_code == 400
    assert "尚未解析完成" in match.json()["detail"]
