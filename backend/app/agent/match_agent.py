"""LangGraph workflow: resume text -> ranked MatchAnalysis per job.

Pipeline: retrieve top-k jobs from the vector store -> analyze each job
with the LLM -> rank by score.
"""

import logging
from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

from app.agent.prompts import MATCH_SYSTEM
from app.core import llm
from app.core.config import get_settings
from app.models.job import Job
from app.schemas.match import MatchAnalysis
from app.services.job_service import job_text
from app.vectordb.store import get_job_vector_store

logger = logging.getLogger(__name__)


class MatchState(TypedDict):
    resume_text: str
    jobs: list[Job]
    top_k: int
    selected_jobs: list[Job]
    # (job_id, analysis) pairs, sorted by score desc at the end
    results: list[tuple[int, MatchAnalysis]]


def _retrieve(state: MatchState) -> dict:
    jobs = state["jobs"]
    top_k = state["top_k"]
    if len(jobs) <= top_k:
        return {"selected_jobs": jobs}

    try:
        ids = get_job_vector_store().search(state["resume_text"], k=top_k)
        by_id = {job.id: job for job in jobs}
        selected = [by_id[job_id] for job_id in ids if job_id in by_id]
        # Fall back to the remaining jobs if vector search came up short.
        for job in jobs:
            if len(selected) >= top_k:
                break
            if job.id not in {j.id for j in selected}:
                selected.append(job)
        return {"selected_jobs": selected}
    except Exception:  # noqa: BLE001 - matching must not die on vector-store issues
        logger.exception("vector search failed, falling back to all jobs")
        return {"selected_jobs": jobs[:top_k]}


def _analyze(state: MatchState) -> dict:
    structured = llm.get_text_llm().with_structured_output(
        MatchAnalysis, method="function_calling"
    )
    results: list[tuple[int, MatchAnalysis]] = []
    for job in state["selected_jobs"]:
        user = f"岗位信息：\n{job_text(job)}\n\n候选人简历：\n{state['resume_text']}"
        messages = [SystemMessage(content=MATCH_SYSTEM), HumanMessage(content=user)]
        analysis = structured.invoke(messages)
        results.append((job.id, analysis))
    return {"results": results}


def _rank(state: MatchState) -> dict:
    results = sorted(state["results"], key=lambda item: item[1].score, reverse=True)
    return {"results": results}


def build_match_graph():
    graph = StateGraph(MatchState)
    graph.add_node("retrieve", _retrieve)
    graph.add_node("analyze", _analyze)
    graph.add_node("rank", _rank)
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "analyze")
    graph.add_edge("analyze", "rank")
    graph.add_edge("rank", END)
    return graph.compile()


def run_match(resume_text: str, jobs: list[Job], top_k: int | None = None) -> list[tuple[int, MatchAnalysis]]:
    """Match a resume against jobs; returns (job_id, analysis) ranked desc."""
    if not resume_text.strip() or not jobs:
        return []
    state = build_match_graph().invoke(
        {
            "resume_text": resume_text,
            "jobs": jobs,
            "top_k": top_k or get_settings().match_top_k,
            "selected_jobs": [],
            "results": [],
        }
    )
    return state["results"]
