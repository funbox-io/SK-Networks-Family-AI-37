---
day: 058
date: 2026-11-30
weekday: 월
week: 14
phase: LLM (초거대언어모델)
title: LLM 13일차 — MCP(Model Context Protocol) · 호스트 · 클라이언트 · 서버 3계층 · JSON-RPC 2.0 over stdio · MCPServer 도구 서버 · MCPAdapter 클라이언트 · 데이터 계약(Pydantic) · 메인 가드
tags: python, llm, agent, mcp, model-context-protocol, mcp-server, mcp-client, mcp-host, MCPServer, MCPAdapter, langchain-mcp, fastmcp, json-rpc, jsonrpc-2.0, stdio, streamable-http, sse, subprocess, tools, resources, prompts, tools/list, tools/call, initialize, structuredContent, isError, pydantic, BaseModel, Field, json-schema, data-contract, async, await, async-with, ainvoke, json.loads, JSONDecodeError, main-guard, __name__, sys.executable, f-string, microservices, client-server
---

# Day 058 · 2026-11-30 (월)

`LLM (초거대언어모델)` · 14주차

> **한 줄 요약** — LangGraph 멀티 에이전트를 한 프로그램 안에 두는 대신, 기능을 **독립 서버(프로세스)** 로 나누고 표준 규약 **MCP** 로 연결하는 방법을 배웠다. '인사 전문가' 서버(`MCPServer` + `@tool`)와 '업무 지시자' 클라이언트(`MCPAdapter`)를 실행해 보니, 클라이언트가 서버 파일을 **서브프로세스로 띄우고 stdin/stdout 으로 JSON-RPC 메시지를 한 줄씩** 주고받았다(`initialize` → `tools/list` → `tools/call`). 응답은 JSON **문자열**을 담은 텍스트 블록이라 변환 함수가 필요했는데, 입력이 스키마에 안 맞으면 서버가 함수 전에 거절하며 **JSON 이 아닌 문장**을 보내 원본 변환 함수가 `JSONDecodeError` 로 멈췄다. 서버를 매번 새로 띄우면 같은 일 3번에 **2.02초**, 한 세션에서 하면 **0.61초**(실제 호출은 약 10ms)였다.

📂 실습 노트북
- [`lecture/mcp_single_server_client.ipynb`](./lecture/mcp_single_server_client.ipynb) — MCP 3계층 · 정리판 서버 · 메인 가드 · 도구 명세 · JSON-RPC 직접 주고받기 · 오류 경로 · stdout 오염 · 세션 비용 · 정리판 클라이언트 (필기 `tool_server_architecture.py` · `client_architecture.py`)
- [`lecture/mcp_greeting_server.py`](./lecture/mcp_greeting_server.py) · [`lecture/mcp_greeting_client.py`](./lecture/mcp_greeting_client.py) — 정리판 서버 · 클라이언트 (`python mcp_greeting_client.py`)

🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (서버 · 클라이언트를 실제로 실행한 메시지 · 시간)
📖 교재 → `AI Agent` 교재(v2) **p.150~173** (개발 시나리오 3단계 웹 APP 소개 / 25-3. MCP — 필요한 이유 · 서버-클라이언트 구조 · 개요 · 3계층 아키텍처 · 구성요소 · 컨텍스트 · JSON-RPC 2.0 · 표준화 · 실습 환경 · 단일 서버-클라이언트 실습 · 메인 가드) — 다음은 p.174 멀티 서버 + LangGraph 오케스트레이터
📝 필기 → [`tool_server_architecture.py`](./lecture/tool_server_architecture.py) (서버) · [`client_architecture.py`](./lecture/client_architecture.py) (클라이언트)

⚙️ **설치 · 실행** — `pip install --upgrade "mcp>=2.0.0" "langchain[mcp]>=1.4.0"` → 두 파일을 같은 폴더에 → 터미널에서 `python client_architecture.py` (서버는 클라이언트가 띄운다 · **API 키 필요 없음**)

> **출력 표시** — 모든 셀을 실제로 실행했다 (서버 프로세스를 띄워 주고받은 실제 메시지 · 시간)

---

## 1. 왜 MCP 인가 · 3계층 (교재 p.153~162)

| 단계 | 모양 | 한계 · 장점 |
|---|---|---|
| 단일 에이전트 | 데이터 하나 · 정해진 도구 | 유능한 개인 — 정확성 · 효율 한계 |
| 멀티 에이전트 (LangGraph) | 한 프로그램 안의 전문 에이전트들 (모놀리식) | 한 부분만 따로 늘리기 어렵고 디버깅이 어려워짐 |
| MCP | 기능마다 **독립 서버** + 표준 규약 | 서버별 확장 · 서버마다 다른 기술 · 책임 분리 |

| 계층 | 오늘 코드에서 | 하는 일 |
|---|---|---|
| 호스트 (Host) | `client_architecture.py` 를 실행한 파이썬 (`main()`) | 클라이언트를 만들고 결과를 사용 (LLM · 사용자 승인 쪽) |
| 클라이언트 (Client) | `MCPAdapter(config)` | 서버 프로세스를 띄워 세션을 맺고 JSON-RPC 메시지를 주고받음 |
| 서버 (Server) | `MCPServer('GreetingServer')` | 도구 · 리소스 · 프롬프트(컨텍스트 3형태)를 표준 규격으로 제공 |

![MCP 3계층 애니메이션](./lecture/images/anim_01_mcp_three_layers.gif)

🎬 클라이언트를 실행했을 때 실제로 일어나는 순서. ① `async with MCPAdapter(config)` 가 서버 파일을 별도 프로세스로 띄우고 → ② `initialize`(serverInfo `GreetingServer`) → ③ `tools/list` → ④ `tools/call` 로 `{"input_data": …}` 를 stdin 에 쓰고 → ⑤ stdout 으로 텍스트 블록이 돌아오면 → ⑥ 변환 함수가 dict 로 바꿔 '안녕하세요. 박안정님! 만나서 반갑습니다.' 를 출력한다.

---

## 2. 서버 — 함수를 도구로 (교재 p.167~170 · 필기 `tool_server_architecture.py`)

```python
mcp_server = MCPServer(name="GreetingServer")            # ① 서버 객체 (mcp 2.x)

class GreetingInput(BaseModel):                          # ② 데이터 계약 → JSON 스키마로 공개
    name: str = Field(description="인사할 사람의 이름")
    language: str = Field(description="사용할 언어 ('한국어', 'English')")

@mcp_server.tool()                                       # ③ 함수 이름 = 도구 이름, docstring = 도구 설명
def create_greeting(input_data: GreetingInput) -> dict[str, Any]:
    ...                                                  # ④ try/except → {"result": …} 또는 {"error": …}

if __name__ == "__main__":                               # 메인 가드 (p.172) — import 할 때는 서버가 안 켜짐
    mcp_server.run(transport="stdio")                    # ⑤
```

| 확인 | 결과 |
|---|---|
| 노트북에서 `import` | 서버가 켜지지 않음 · `create_greeting` 은 그대로 파이썬 함수 (직접 호출 가능) |
| 메인 가드 없는 파일을 `import` | 맨 아래 코드가 바로 실행됨 |
| 도구 입력 스키마 | `required: ["input_data"]` → `$defs.GreetingInput.required: ["name", "language"]` — 클라이언트가 `{"input_data": {...}}` 로 감싸는 이유 |

---

## 3. 선 위의 실제 메시지 — JSON-RPC 2.0 over stdio (교재 p.164)

![JSON-RPC 메시지 애니메이션](./lecture/images/anim_02_jsonrpc_stdio_messages.gif)

🎬 `MCPAdapter` 없이 서버를 직접 띄워 stdin 에 JSON 을 한 줄씩 쓰고 stdout 을 읽은 실제 결과. 정상 호출은 초록, 서버가 `{"error"}` 를 '결과로' 돌려준 경우는 노랑, 없는 도구는 `isError: true`(주황), 없는 메서드 `subtract` 는 규약 오류 `-32601`(빨강), `params` 를 배열로 보내면 응답이 아예 없다(회색).

```json
→ {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
   "params": {"name": "create_greeting", "arguments": {"input_data": {"name": "박안정", "language": "한국어"}}}}
← {"jsonrpc": "2.0", "id": 3, "result": {"content": [{"type": "text", "text": "{\n  \"result\": {…}\n}"}],
   "isError": false, "structuredContent": {"result": {"greeting": "안녕하세요. 박안정님! 만나서 반갑습니다."}}}}
```

---

## 4. 클라이언트 — 응답 모양과 오류 경로 (교재 p.171 · 필기 `client_architecture.py`)

| 과정 | 코드 |
|---|---|
| 서버 실행 설정 | `{'mcpServers': {'GreetingServer': {'command': sys.executable, 'args': [서버 경로]}}}` — 같은 가상환경의 파이썬으로 |
| 연결 · 도구 목록 | `async with MCPAdapter(config) as client:` → `await client.list_tools()` |
| 호출 | `await tool.ainvoke({"input_data": {...}})` → `[{'type': 'text', 'text': '{"result": …}', 'id': …}]` |
| 변환 | `parse_tool_response()` — 텍스트 이어 붙이기 → `json.loads` |

![데이터 계약 애니메이션](./lecture/images/anim_03_data_contract_paths.gif)

🎬 입력 4가지가 지나가는 길. 정상 · 지원 안 하는 언어는 함수가 실행돼 JSON 이 돌아온다. `language` 가 빠지거나 `input_data` 로 감싸지 않으면 **함수 실행 전 스키마 검증에서 거절**되고 `Error executing tool …` 문장(JSON 아님)이 와서 원본 변환 함수가 `JSONDecodeError` 로 멈춘다. 고친 함수는 `{"error": 문장}` 으로 돌려준다.

- 변환 함수 없이 : 도구 호출 형식(`{'type': 'tool_call', …}`)으로 부르면 `ToolMessage.artifact['structured_content']` 에 dict 가 바로 들어 있다

---

## 5. 📝 stdout 은 메시지 전용

![stdout 오염 애니메이션](./lecture/images/anim_04_stdout_pollution.gif)

🎬 원본 서버의 주석 `print` 를 풀어 실행. 파일 맨 위 print 는 **stdout(메시지 통로)** 에 일반 글자로 섞였고(이번 클라이언트는 그 줄을 건너뛰어 동작했지만 규격 위반), 도구 함수 안의 print 는 `MCPServer` 가 stderr 로 돌려 안전했다 → 서버 로그는 `print(..., file=sys.stderr)`.

---

## 6. 세션 비용 — 서버를 몇 번 띄우나

![세션 비용 애니메이션](./lecture/images/anim_05_session_cost.gif)

🎬 인사말 3개를 만들 때 실제 측정 시간. A(세션 1번)는 연결 · 서버 시작 · 도구 목록에 0.6초쯤 쓰고 호출 3번은 합쳐 약 10ms 로 끝났다(0.61초). B(호출마다 `async with`)는 서버를 3번 띄워 2.02초(3.3배) — 여러 번 부를 일은 한 블록 안에서.

---

## 정리

| 흐름 | 코드 · 메시지 |
|---|---|
| 서버 정의 | `MCPServer` + `BaseModel` 입력 + `@tool()` + `run(transport="stdio")` |
| 연결 | `async with MCPAdapter(config)` → 서버 서브프로세스 + `initialize` |
| 명세 | `list_tools()` ↔ `tools/list` (이름 · docstring · 입력 스키마) |
| 호출 | `ainvoke({"input_data": …})` ↔ `tools/call` |
| 결과 | `content[0].text`(JSON 문자열) → `json.loads` / `structuredContent` |
| 오류 3종 | 함수 안 오류 → `{"error"}` 정상 응답 · 스키마 불일치/없는 도구 → `isError` 문장 · 없는 메서드 → `-32601` |

---

## 🔁 복습

**필기 · 교재에서 고친 부분**
- [x] 클라이언트 `parse_tool_response` — 스키마 검증 오류 문장(JSON 아님)에서 `JSONDecodeError` → `{"error": 원문}` 으로
- [x] 클라이언트 `print(f'오류 메시지: {response_data['error']}')` — f-string 안 같은 따옴표는 Python 3.12 부터 → 3.11 에서 `SyntaxError` 확인 → `response_data["error"]`
- [x] 클라이언트 도구 0개면 경고 후 `tools[0]` → `IndexError` → 이름으로 찾고 없으면 `return`
- [x] 서버 docstring 의 `# docstring 작성` · `# 기능:` 메모 줄이 **도구 설명으로 그대로 공개**됨(`tools/list`) → 설명 문장만
- [x] 서버 오류 메시지 — 삼중 따옴표 f-string 이라 줄바꿈 + 공백 16칸이 섞임 → 한 줄
- [x] 서버 주석 `print` · 안 쓰는 `import sys` → stdout 은 JSON-RPC 전용, 로그는 `file=sys.stderr`
- [x] 교재 p.158 '(Stdio 또는 SSE 통신)' → p.162 처럼 stdio · **Streamable HTTP** 가 현재 표준 (SSE 단독 방식은 예전 방식)
- [x] 교재 p.164 `"method": "subtract", "params": [42, 23]` → JSON-RPC 일반 예시. MCP 도구 호출은 `tools/call` + `params` 객체, `subtract` 는 `-32601`, 배열 `params` 는 응답 없음
- [x] 교재 p.175 `onduct_market_research` → `conduct_market_research` (다음 시간 범위 · 오타)

**직접 해본 것**
- 서버 파일을 `import` 해 도구 명세 · 입력 스키마 · 함수 직접 호출 확인, 메인 가드 있음/없음 비교
- `asyncio.create_subprocess_exec` 로 서버를 띄워 JSON-RPC 메시지 7개를 직접 주고받기
- 입력 4가지로 원본 vs 고친 변환 함수 비교 · `structured_content` 로 바로 꺼내기
- 주석 `print` 를 풀어 stdout / stderr 로 어디로 가는지 확인
- 세션 1번 vs 호출마다 세션 시간 측정
- `FuncAnimation` 으로 3계층 · 메시지 · 데이터 계약 · stdout 오염 · 세션 비용 애니메이션

**막혔던 부분 / 질문**
- [ ] `language: Literal['한국어', 'English']` 로 바꾸면 스키마가 막아 주지만 오류가 `{"error"}` 대신 `isError` 문장이 된다 — 어느 쪽이 클라이언트에 편할까
- [ ] 원격 서버 : `run(transport="streamable-http")` + `MCPAdapter("http://…/mcp")` 로 바꿔 보기
- [ ] 호스트가 LLM 일 때 : `create_agent(model, await adapter.list_tools())` 로 LLM 이 도구를 고르게 하기
- [ ] 다음 시간 : 멀티 서버(시장 조사 · 보고서 작성) + LangGraph 오케스트레이터 + 체크포인터 (교재 p.174~)

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

---

## 🔗 참고 링크

- [Model Context Protocol — 아키텍처 · 규격](https://modelcontextprotocol.io/specification) · [전송 방식(stdio · Streamable HTTP)](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) · [FastMCP](https://gofastmcp.com/)
- [LangChain MCP](https://docs.langchain.com/oss/python/langchain/mcp)
- [JSON-RPC 2.0 규격](https://www.jsonrpc.org/specification)
- 이전 : [Day 057 — PydanticAI Agent · 서울시 상권 분석 멀티 에이전트](../2026-11-27/README.md)
