# 시장 조사 전문가 MCP 서버 — Tavily 웹 검색 (⏳ TAVILY_API_KEY 필요)
import os
import sys
from typing import Any
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from mcp.server.mcpserver import MCPServer

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))   # 서버도 자기 폴더의 .env 를 읽는다
from langchain_tavily import TavilySearch

mcp_server = MCPServer(name="MarketResearchExpert")
search_tool = TavilySearch(max_results=3)


class ResearchInput(BaseModel):
    topic: str = Field(description="시장 조사 주제 (예: '2026년 국내 전기차 충전 시장')")


@mcp_server.tool()
async def conduct_market_research(input_data: ResearchInput) -> dict[str, Any]:
    """주제로 웹을 검색해 시장 조사 자료(제목 · 내용 · 출처 URL) 최대 3건을 돌려준다.

    성공 : {"result": {"topic": ..., "items": [...]}} · 실패 : {"error": ...}
    """
    try:
        found = await search_tool.ainvoke({"query": input_data.topic})
        items = [{"title": r.get("title", ""), "content": r.get("content", "")[:500], "url": r.get("url", "")}
                 for r in found.get("results", [])]
        return {"result": {"topic": input_data.topic, "items": items}}
    except Exception as e:
        return {"error": f"시장 조사 중 오류 발생: {e}"}


if __name__ == "__main__":
    print("MarketResearchExpert 시작 (stdio)", file=sys.stderr)    # stdout 은 JSON-RPC 전용 (Day 058)
    mcp_server.run(transport="stdio")
