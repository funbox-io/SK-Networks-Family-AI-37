# 중앙 지휘(Orchestrator) 클라이언트 — 필기 multiserver_client.py 를 완성한 것
# 흐름 : 사용자 요청 → supervisor_node → research_node → supervisor_node → report_node → END
# 실행 : python multiserver_client_completed.py  (키가 없으면 🧪 모의 서버 · 규칙 supervisor)
import os
import sys
import json
import asyncio
import warnings
from functools import partial
from typing import Annotated, Any, Literal

warnings.filterwarnings("ignore", message=".*langchain.mcp.*beta")
os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from pydantic_ai.models.function import FunctionModel, AgentInfo
from pydantic_ai.messages import ModelResponse, ToolCallPart
from langchain.mcp import MCPAdapter
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

folder_path = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(folder_path, ".env"))
HAS_KEYS = bool(os.getenv("OPENAI_API_KEY")) and bool(os.getenv("TAVILY_API_KEY"))


def get_tool(tool_map: dict[str, Any], server_name: str, tool_name: str) -> Any:
    """서버가 2개 이상이면 '{server_name}_{tool_name}', 1개면 원래 이름으로 도구를 찾는다"""
    for key in (f"{server_name}_{tool_name}", tool_name):
        if key in tool_map:
            return tool_map[key]
    raise KeyError(f"도구를 찾을 수 없습니다: {server_name}_{tool_name} 또는 {tool_name}")


def parse_tool_response(response: Any) -> dict[str, Any]:
    if isinstance(response, dict):
        return response
    raw = "".join(i.get("text", "") for i in response if isinstance(i, dict) and i.get("type") == "text") \
        if isinstance(response, list) else str(response)
    try:
        return json.loads(raw) if raw else {"error": "빈 응답"}
    except json.JSONDecodeError:
        return {"error": raw.splitlines()[0]}


class AgentState(BaseModel):
    messages: Annotated[list[BaseMessage], add_messages] = []
    research_raw: str = ""                                          # 리듀서 없음 → 턴마다 비워 줘야 함
    next_step: Literal["research", "report", "end"] = "research"


class SupervisorDecision(BaseModel):
    next_step: Literal["research", "report", "end"] = Field(description="다음 작업")
    reason: str = Field(description="이유 한 문장")


INSTRUCTIONS = ("당신은 시장 분석 팀의 감독자입니다. 상태를 보고 다음 작업 하나를 고르세요. "
                "research: 조사 자료가 없을 때 / report: 조사 자료는 있고 보고서가 없을 때 / end: 보고서를 이미 썼을 때")


def rule_supervisor(messages, info: AgentInfo) -> ModelResponse:       # 🧪 키가 없을 때의 가짜 LLM
    prompt = messages[-1].parts[-1].content
    step = "end" if "마지막 메시지: AI 보고서" in prompt else "research" if "조사 자료: 없음" in prompt else "report"
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {"next_step": step, "reason": "규칙"})])


supervisor_agent = Agent("openai:gpt-5-nano" if HAS_KEYS else FunctionModel(rule_supervisor),
                         output_type=SupervisorDecision, instructions=INSTRUCTIONS)


def state_summary(state: AgentState) -> str:
    last = state.messages[-1] if state.messages else None
    return (f"사용자 질문: {last.content if isinstance(last, HumanMessage) else '-'}\n"
            f"조사 자료: {'있음' if state.research_raw else '없음'}\n"
            f"마지막 메시지: {'AI 보고서' if isinstance(last, AIMessage) else '사용자 질문'}")


async def supervisor_node(state: AgentState) -> dict:
    decision = (await supervisor_agent.run(state_summary(state))).output
    print(f"[Node: Supervisor] → {decision.next_step} ({decision.reason})")
    return {"next_step": decision.next_step}


async def research_node(state: AgentState, tool_map: dict) -> dict:
    tool = get_tool(tool_map, "MarketResearchExpert", "conduct_market_research")
    data = parse_tool_response(await tool.ainvoke({"input_data": {"topic": state.messages[-1].content}}))
    if "result" not in data:
        return {"messages": [AIMessage(f"조사 실패: {data['error']}")], "next_step": "end"}
    print(f"[Node: Research] 자료 {len(data['result']['items'])}건")
    return {"research_raw": json.dumps(data["result"], ensure_ascii=False)}


async def report_node(state: AgentState, tool_map: dict) -> dict:
    question = next(m.content for m in reversed(state.messages) if isinstance(m, HumanMessage))
    tool = get_tool(tool_map, "ReportWritingExpert", "write_final_report")
    data = parse_tool_response(await tool.ainvoke(
        {"input_data": {"user_query": question, "research_summary": state.research_raw}}))
    report = data["result"]["report"] if "result" in data else f"보고서 실패: {data['error']}"
    print(f"[Node: Report] {len(report)}자")
    return {"messages": [AIMessage(report)], "next_step": "end"}


def route_next(state: AgentState) -> str:
    return {"research": "research_node", "report": "report_node", "end": END}[state.next_step]


async def main() -> None:
    market = "market_research_server.py" if HAS_KEYS else "fake_market_research_server.py"
    report = "report_writing_server.py" if HAS_KEYS else "fake_report_writing_server.py"
    mcp_config = {"mcpServers": {
        "MarketResearchExpert": {"command": sys.executable, "args": [os.path.join(folder_path, market)]},
        "ReportWritingExpert": {"command": sys.executable, "args": [os.path.join(folder_path, report)]}}}
    try:
        async with MCPAdapter(mcp_config) as client, \
                AsyncSqliteSaver.from_conn_string(os.path.join(folder_path, "orchestrator.sqlite")) as memory:
            tool_map = {tool.name: tool for tool in await client.list_tools()}
            print("도구 목록:", list(tool_map))                      # 📝 객체 전체 대신 이름만
            graph = StateGraph(AgentState)
            graph.add_node("supervisor_node", supervisor_node)
            graph.add_node("research_node", partial(research_node, tool_map=tool_map))
            graph.add_node("report_node", partial(report_node, tool_map=tool_map))
            graph.add_edge(START, "supervisor_node")
            graph.add_conditional_edges("supervisor_node", route_next)
            graph.add_edge("research_node", "supervisor_node")
            graph.add_edge("report_node", END)
            agent = graph.compile(checkpointer=memory)
            config = {"configurable": {"thread_id": "cli-user"}}
            questions = sys.argv[1:] or ["2026년 국내 전기차 충전 시장 분석해줘"]
            for q in questions:
                final = await agent.ainvoke({"messages": [HumanMessage(q)], "research_raw": "", "next_step": "research"},
                                            config=config)
                print(final["messages"][-1].content, end="\n\n")
    except Exception as e:                                             # 📝 연결 · 그래프 오류를 구분해 출력
        print(f"실행 중 오류: {type(e).__name__}: {e}")


if __name__ == "__main__":
    asyncio.run(main())
