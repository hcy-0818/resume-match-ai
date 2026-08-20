"""Structured resume schema — the target of LLM structured output.

Field descriptions are written for the LLM to understand what to extract.
"""

from pydantic import BaseModel, Field


class Education(BaseModel):
    school: str = Field(description="学校名称")
    degree: str = Field(description="学历/学位，如本科、硕士")
    major: str = Field(description="专业")
    start_date: str = Field(default="", description="入学时间，格式 YYYY-MM 或 YYYY")
    end_date: str = Field(default="", description="毕业时间，格式 YYYY-MM 或 YYYY")


class WorkExperience(BaseModel):
    company: str = Field(description="公司名称")
    position: str = Field(description="职位名称")
    start_date: str = Field(default="", description="入职时间，格式 YYYY-MM")
    end_date: str = Field(default="", description="离职时间，格式 YYYY-MM；至今则为空")
    description: str = Field(default="", description="工作职责与业绩描述")


class Project(BaseModel):
    name: str = Field(description="项目名称")
    role: str = Field(default="", description="担任角色")
    tech_stack: list[str] = Field(default_factory=list, description="使用的技术栈")
    description: str = Field(default="", description="项目内容与成果")


class ResumeInfo(BaseModel):
    """Structured information extracted from a resume."""

    name: str = Field(description="姓名")
    phone: str = Field(default="", description="联系电话，未提及则为空字符串")
    email: str = Field(default="", description="邮箱，未提及则为空字符串")
    city: str = Field(default="", description="所在城市")
    years_of_experience: float | None = Field(
        default=None, description="工作年限（年，可为小数），无法判断则为 null"
    )
    education: list[Education] = Field(default_factory=list, description="教育经历列表")
    work_experience: list[WorkExperience] = Field(
        default_factory=list, description="工作经历列表"
    )
    projects: list[Project] = Field(default_factory=list, description="项目经历列表")
    skills: list[str] = Field(default_factory=list, description="技能列表，如 Python、Vue3")
    summary: str = Field(default="", description="自我评价/个人总结，未提及则为空字符串")
