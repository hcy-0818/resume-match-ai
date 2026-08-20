"""Structured resume schema validation."""

import pytest
from pydantic import ValidationError

from app.schemas.resume import ResumeInfo


def test_defaults():
    info = ResumeInfo(name="张三")
    assert info.phone == ""
    assert info.years_of_experience is None
    assert info.education == []
    assert info.skills == []


def test_full_payload_roundtrip():
    payload = {
        "name": "李四",
        "phone": "13900000000",
        "email": "lisi@example.com",
        "city": "上海",
        "years_of_experience": 3,
        "education": [{"school": "某大学", "degree": "硕士", "major": "软件工程"}],
        "work_experience": [
            {"company": "某公司", "position": "前端工程师", "description": "Vue3 开发"}
        ],
        "projects": [{"name": "后台管理系统", "tech_stack": ["Vue3", "TypeScript"]}],
        "skills": ["Vue3", "TypeScript"],
        "summary": "前端工程师",
    }
    info = ResumeInfo.model_validate(payload)
    assert info.model_dump()["education"][0]["school"] == "某大学"


def test_missing_name_rejected():
    with pytest.raises(ValidationError):
        ResumeInfo.model_validate({})


def test_unknown_fields_stripped():
    info = ResumeInfo.model_validate({"name": "王五", "unknown_field": "x"})
    assert not hasattr(info, "unknown_field")
