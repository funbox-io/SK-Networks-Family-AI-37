# 인사 전문가 MCP 서버 (정리판) — 클라이언트가 이 파일을 서브프로세스로 실행하고 stdin/stdout 으로 대화한다
import sys                                          # 📝 원본은 import 만 하고 안 씀 → 로그를 stderr 로 보낼 때 사용
from typing import Any
from pydantic import BaseModel, Field
from mcp.server.mcpserver import MCPServer          # mcp 2.x — (1.x 의 FastMCP 가 이름이 바뀐 것)

mcp_server = MCPServer(name="GreetingServer")       # ① 도구 서버 객체


class GreetingInput(BaseModel):                     # ② 도구 입력 자료형 → 클라이언트에 JSON 스키마로 공개된다
    name: str = Field(description="인사할 사람의 이름")
    language: str = Field(description="사용할 언어 ('한국어', 'English')")


@mcp_server.tool()                                  # ③ 함수 이름 → 도구 이름, docstring → 도구 설명(LLM 이 읽는 글)
def create_greeting(input_data: GreetingInput) -> dict[str, Any]:
    """입력 받은 이름과 언어로 인사 메시지를 만든다.

    지원 언어: '한국어', 'English'
    성공하면 {"result": {"greeting": ...}}, 실패하면 {"error": "..."} 를 돌려준다.
    """
    # 📝 원본 docstring 의 '# docstring 작성' · '# 기능:' 같은 메모 줄은 도구 설명으로 그대로 공개돼 지웠다
    messages = {                                    # 언어(key) → 인사말(value)
        "한국어": f"안녕하세요. {input_data.name}님! 만나서 반갑습니다.",
        "English": f"Hello, {input_data.name}! It's a pleasure to meet you.",
    }
    try:                                            # ④ 어떤 오류도 {"error": ...} 로 돌려준다
        message = messages.get(input_data.language)
        if message is None:
            # 📝 원본은 삼중 따옴표 f-string 이라 오류 문장에 줄바꿈 + 공백 16칸이 섞였다 → 한 줄로
            raise ValueError(f"'{input_data.language}' 는 지원하지 않는 언어입니다. 지원되는 언어: {list(messages)}")
        return {"result": {"greeting": message}}
    except Exception as e:
        return {"error": f"인사말 생성 중 오류 발생: {e}"}


if __name__ == "__main__":                          # 메인 가드 — import 할 때는 서버가 켜지지 않는다 (p.172)
    print("GreetingServer 시작 (stdio)", file=sys.stderr)   # 📝 stdout 은 JSON-RPC 전용 → 로그는 stderr 로 (§7)
    mcp_server.run(transport="stdio")              # ⑤
