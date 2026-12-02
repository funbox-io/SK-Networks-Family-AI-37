# 🧪 모의 보고서 서버 — 진짜와 같은 이름 · 스키마, LLM 대신 자료를 정해진 틀에 채움
import sys
import json
from typing import Any
from pydantic import BaseModel, Field
from mcp.server.mcpserver import MCPServer

mcp_server = MCPServer(name="ReportWritingExpert")


class ReportInput(BaseModel):
    user_query: str = Field(description="사용자의 원래 질문")
    research_summary: str = Field(description="시장 조사 서버가 돌려준 자료 (JSON 문자열)")


@mcp_server.tool()
async def write_final_report(input_data: ReportInput) -> dict[str, Any]:
    """(모의) 질문과 조사 자료로 보고서를 만든다."""
    try:
        data = json.loads(input_data.research_summary)
        lines = [f"# 보고서 : {input_data.user_query}", f"(조사 주제 : {data['topic']})", "## 핵심 요약 (모의)"]
        lines += [f"- {it['content']}" for it in data["items"]]
        lines += ["## 출처"] + [f"- {it['url']}" for it in data["items"]]
        return {"result": {"report": "\n".join(lines)}}
    except Exception as e:
        return {"error": f"보고서 작성 중 오류 발생: {e}"}


if __name__ == "__main__":
    print("(모의) ReportWritingExpert 시작", file=sys.stderr)
    mcp_server.run(transport="stdio")
