# 보고서 작성 전문가 MCP 서버 — LLM 으로 보고서 작성 (⏳ OPENAI_API_KEY 필요)
import os
import sys
from typing import Any
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from mcp.server.mcpserver import MCPServer

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

mcp_server = MCPServer(name="ReportWritingExpert")
llm = ChatOpenAI(model="gpt-5-nano")            # 📝 gpt-5-nano 는 2026-12-11 지원 종료 예정 — 이후 모델 이름 교체
prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 시장 분석 보고서 작성 전문가입니다. 조사 자료에 있는 사실만 사용하고, 출처 URL 을 함께 적으세요. "
               "형식: # 제목 / ## 핵심 요약(3줄) / ## 근거 / ## 출처"),
    ("human", "질문: {user_query}\n\n조사 자료(JSON):\n{research_summary}"),
])
chain = prompt | llm


class ReportInput(BaseModel):
    user_query: str = Field(description="사용자의 원래 질문")
    research_summary: str = Field(description="시장 조사 서버가 돌려준 자료 (JSON 문자열)")


@mcp_server.tool()
async def write_final_report(input_data: ReportInput) -> dict[str, Any]:
    """사용자 질문과 시장 조사 자료로 최종 보고서(마크다운)를 작성한다.

    성공 : {"result": {"report": ...}} · 실패 : {"error": ...}
    """
    try:
        if not input_data.research_summary.strip():
            raise ValueError("조사 자료가 비어 있어 보고서를 쓸 수 없습니다.")
        answer = await chain.ainvoke(input_data.model_dump())
        return {"result": {"report": answer.content}}
    except Exception as e:
        return {"error": f"보고서 작성 중 오류 발생: {e}"}


if __name__ == "__main__":
    print("ReportWritingExpert 시작 (stdio)", file=sys.stderr)
    mcp_server.run(transport="stdio")
