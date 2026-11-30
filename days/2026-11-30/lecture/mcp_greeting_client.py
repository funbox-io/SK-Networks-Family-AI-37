# 업무 지시자 MCP 클라이언트 (정리판) — 실행 : python mcp_greeting_client.py
import os
import sys
import json
import asyncio
import warnings
from typing import Any

warnings.filterwarnings("ignore", message=".*langchain.mcp.*beta")   # beta 경고만 숨김
from langchain.mcp import MCPAdapter

FOLDER = os.path.dirname(os.path.abspath(__file__))                 # 이 파일이 있는 폴더 (터미널 위치와 무관)
SERVER_PATH = os.path.join(FOLDER, "mcp_greeting_server.py")


def parse_tool_response(response: Any) -> dict[str, Any]:
    """MCP 도구 응답(텍스트 블록 리스트 · 문자열 · dict) → dict"""
    if isinstance(response, dict):
        return response
    if isinstance(response, list):                                  # [{'type': 'text', 'text': '...'}, ...]
        raw_text = "".join(item.get("text", "") for item in response
                           if isinstance(item, dict) and item.get("type") == "text")
    elif isinstance(response, str):
        raw_text = response
    else:
        return {"error": f"지원하지 않는 응답 형식입니다: {type(response).__name__}"}
    if not raw_text:
        return {"error": "빈 응답을 수신했습니다."}
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:                                    # 📝 스키마 검증 오류는 JSON 이 아닌 문장
        return {"error": raw_text.splitlines()[0]}


async def request_greeting(name: str, language: str) -> dict[str, Any]:
    """서버를 띄워 create_greeting 도구를 한 번 호출하고 dict 로 돌려준다"""
    config = {"mcpServers": {"GreetingServer": {"command": sys.executable,   # 같은 가상환경의 파이썬으로 서버 실행
                                                 "args": [SERVER_PATH]}}}
    async with MCPAdapter(config) as client:                        # ① 서버 프로세스 시작 + 세션 연결
        tools = await client.list_tools()                           # ② 도구 명세
        tool = next((t for t in tools if t.name == "create_greeting"), None)   # 📝 순서 대신 이름으로
        if tool is None:
            return {"error": "서버에 create_greeting 도구가 없습니다."}        # 📝 원본은 경고 뒤 tools[0] → IndexError
        raw_response = await tool.ainvoke({"input_data": {"name": name, "language": language}})  # ③ ④
        return parse_tool_response(raw_response)                    # ⑤


async def main() -> None:
    for name, language in [("박안정", "한국어"), ("Kim", "English"), ("박안정", "日本語")]:
        try:
            response_data = await request_greeting(name, language)
        except Exception as e:                                      # 서버 실행 실패 등 통신 자체의 오류
            print(f"클라이언트 실행 중 오류: {type(e).__name__}: {e}")
            continue
        if "result" in response_data:
            print(f"최종 결과: {response_data['result']['greeting']}")
        else:
            print(f"오류 메시지: {response_data['error']}")          # 📝 원본은 f-string 안 같은 따옴표 (3.11 이하 SyntaxError)


if __name__ == "__main__":
    asyncio.run(main())
