"""Fake LLM clients so tests never touch the real API."""


class FakeStructuredOutput:
    """Handles with_structured_output().invoke() by returning canned data."""

    def __init__(self, schema):
        self._schema = schema

    def invoke(self, messages, **kwargs):
        from app.schemas.match import MatchAnalysis
        from app.schemas.resume import ResumeInfo

        if self._schema is ResumeInfo:
            return ResumeInfo(
                name="张三",
                phone="13800138000",
                email="zhangsan@example.com",
                city="杭州",
                years_of_experience=4.5,
                education=[
                    {
                        "school": "示例大学",
                        "degree": "本科",
                        "major": "计算机科学与技术",
                        "start_date": "2015-09",
                        "end_date": "2019-06",
                    }
                ],
                work_experience=[
                    {
                        "company": "某科技有限公司",
                        "position": "Python 后端工程师",
                        "start_date": "2020-07",
                        "end_date": "",
                        "description": "负责 FastAPI 服务开发",
                    }
                ],
                projects=[
                    {
                        "name": "智能推荐系统",
                        "role": "后端负责人",
                        "tech_stack": ["Python", "FastAPI", "MySQL"],
                        "description": "搭建推荐服务",
                    }
                ],
                skills=["Python", "FastAPI", "MySQL", "Redis"],
                summary="热爱技术的后端工程师",
            )
        if self._schema is MatchAnalysis:
            # Score varies with the job title so ranking can be tested.
            text = "".join(str(message.content) for message in messages)
            score = 95 if "岗位：Python" in text else 65
            return MatchAnalysis(
                score=score,
                summary="整体匹配度良好。",
                matched_requirements=["熟悉 Python"],
                missing_requirements=["缺乏大规模分布式经验"],
                suggestions=["学习 Kubernetes", "补充高并发项目经验"],
            )
        raise TypeError(f"unsupported schema: {self._schema}")


class _FakeResponse:
    content = "Name: WANG WU\nSkills: Java, Spring Boot, MySQL"


class _FakeLLM:
    """Minimal duck-typed model: with_structured_output + plain invoke."""

    def with_structured_output(self, schema, **kwargs):
        return FakeStructuredOutput(schema)

    def invoke(self, messages, **kwargs):
        # Used by the vision transcription step.
        return _FakeResponse()


def make_fake_llm():
    return _FakeLLM()
