# 🧪 모의 시장 조사 서버 — 진짜와 같은 이름 · 스키마, 검색 결과만 정해진 모의 문장
import sys
from typing import Any
from pydantic import BaseModel, Field
from mcp.server.mcpserver import MCPServer

mcp_server = MCPServer(name="MarketResearchExpert")


class ResearchInput(BaseModel):
    topic: str = Field(description="시장 조사 주제")


@mcp_server.tool()
async def conduct_market_research(input_data: ResearchInput) -> dict[str, Any]:
    """(모의) 주제에 대한 조사 자료 3건을 돌려준다."""
    t = input_data.topic
    items = [{"title": f"[모의] {t} — 시장 규모", "content": f"모의 자료 : {t} — 최근 3년 연평균 성장률이 두 자릿수라는 보도가 있다.", "url": "https://example.com/a"},
             {"title": f"[모의] {t} — 주요 사업자", "content": f"모의 자료 : {t} — 상위 사업자 3곳이 점유율 절반 이상을 차지한다.", "url": "https://example.com/b"},
             {"title": f"[모의] {t} — 정책", "content": f"모의 자료 : {t} — 정부 보조금과 규제 완화가 수요를 이끈다.", "url": "https://example.com/c"}]
    return {"result": {"topic": t, "items": items}}


if __name__ == "__main__":
    print("(모의) MarketResearchExpert 시작", file=sys.stderr)
    mcp_server.run(transport="stdio")
