"""LangGraph workflow: resume file -> structured ResumeInfo.

Routing: text files go straight to the text LLM. Scanned PDFs and images
are first transcribed to text by the vision LLM, then structured by the
text LLM — qwen-vl is weak at strict schema output, so structuring is
always delegated to qwen-max with function calling.
"""

import base64
from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

from app.agent.prompts import PARSE_TEXT_SYSTEM, TRANSCRIBE_IMAGE_SYSTEM
from app.core import llm
from app.schemas.resume import ResumeInfo
from app.services.file_parser import ParsedFile


class ParseState(TypedDict):
    parsed: ParsedFile
    text: str
    result: ResumeInfo | None


def _route(state: ParseState) -> str:
    return state["parsed"].kind  # "text" | "image"


def _extract_text(state: ParseState) -> dict:
    structured = llm.get_text_llm().with_structured_output(
        ResumeInfo, method="function_calling"
    )
    messages = [
        SystemMessage(content=PARSE_TEXT_SYSTEM),
        HumanMessage(content=f"以下是简历内容：\n\n{state['text']}"),
    ]
    return {"result": structured.invoke(messages)}


def _transcribe_vision(state: ParseState) -> dict:
    content: list[dict] = [{"type": "text", "text": TRANSCRIBE_IMAGE_SYSTEM}]
    for mime, data in state["parsed"].images:
        b64 = base64.b64encode(data).decode("ascii")
        content.append(
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}
        )
    response = llm.get_vision_llm().invoke([HumanMessage(content=content)])
    return {"text": str(response.content)}


def build_parse_graph():
    graph = StateGraph(ParseState)
    graph.add_node("extract_text", _extract_text)
    graph.add_node("transcribe_vision", _transcribe_vision)
    graph.add_conditional_edges(
        START, _route, {"text": "extract_text", "image": "transcribe_vision"}
    )
    graph.add_edge("transcribe_vision", "extract_text")
    graph.add_edge("extract_text", END)
    return graph.compile()


def run_parse(parsed: ParsedFile) -> tuple[ResumeInfo, str]:
    """Parse a resume file.

    Returns (structured info, source text) where source text is the original
    text for text files or the vision transcript for image files.
    """
    state = build_parse_graph().invoke(
        {"parsed": parsed, "text": parsed.text, "result": None}
    )
    return state["result"], state["text"]
