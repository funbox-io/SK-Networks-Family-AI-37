# 2026-11-30 수업 실습 — LLM 13일차 : MCP(Model Context Protocol) 3계층 · JSON-RPC 2.0 · 단일 서버-클라이언트 구현

| 파일 | 내용 |
|---|---|
| `tool_server_architecture.py` | 수업 필기 원본 — '인사 전문가' MCP 서버 (`MCPServer('GreetingServer')` · `GreetingInput` · `@mcp_server.tool()` `create_greeting`) |
| `client_architecture.py` | 수업 필기 원본 — '업무 지시자' 클라이언트 (`MCPAdapter(config)` · `list_tools` · `ainvoke` · `parse_tool_response`) |
| [`mcp_single_server_client.ipynb`](./mcp_single_server_client.ipynb) | 교재 p.150~173 정리 · 실행본 — MCP 를 쓰는 이유 · 3계층 → 정리판 서버 → 메인 가드 → 도구 명세(입력 스키마) → **JSON-RPC 메시지 직접 주고받기** → 클라이언트 응답 모양 → 오류 경로 실험(원본 vs 고친 변환 함수) → `structured_content` → 원본 클라이언트 함정(3.11 SyntaxError · 도구 0개 · 문자열 경로) → stdout 오염 → 세션 비용 → 정리판 클라이언트 실행 |
| [`mcp_greeting_server.py`](./mcp_greeting_server.py) | 정리판 서버 (노트북 `%%writefile` 로 만든 것과 같음) |
| [`mcp_greeting_client.py`](./mcp_greeting_client.py) | 정리판 클라이언트 — `python mcp_greeting_client.py` |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 (서버 · 클라이언트를 실제로 실행한 메시지 · 시간으로 그림) |

교재 PDF 는 올리지 않았다. 오늘 실습은 API 키가 필요 없다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| 표시 없음 | 정리 노트북에서 실제로 실행한 셀 — 서버 프로세스를 실제로 띄워 주고받은 메시지 · 시간이다 (`⏳` · `🧪` 셀 없음) |

## 실행 방법
1. `pip install --upgrade "mcp>=2.0.0" "langchain[mcp]>=1.4.0"` (`fastmcp` 가 같이 설치됨)
2. 서버 · 클라이언트 파일을 **같은 폴더**에 두고 터미널에서 `python client_architecture.py` 또는 `python mcp_greeting_client.py` — 서버는 클라이언트가 서브프로세스로 띄운다
3. 노트북은 맨 위부터 실행 (Windows Jupyter 에서 서브프로세스 셀이 `NotImplementedError` 면 터미널에서 `.py` 실행)
4. 정리 환경 : Python 3.13 · `mcp 2.3.0` · `langchain 1.5.0` (`langchain.mcp` beta) · `fastmcp 4.2.6` · `pydantic 2.14.3`

## 결과 요약
| 실습 | 결과 |
|---|---|
| 원본 실행 | `최종 결과: 안녕하세요. 박안정님! 만나서 반갑습니다.` |
| 도구 명세 | 이름 `create_greeting` · 설명 = docstring · 입력 스키마 맨 바깥 키 `input_data` → `$defs.GreetingInput`(name · language 필수) |
| `tools/call` 응답 | `content[0].text` = JSON **문자열** + `structuredContent` = 객체 · `isError: false` |
| `ainvoke` 결과 | `[{'type': 'text', 'text': '{"result": …}', 'id': …}]` — 그래서 `json.loads` 변환 함수가 필요 |
| 지원 안 하는 언어 | 서버 `try/except` → `{"error": "… '日本語' 는 지원하지 않는 언어입니다 …"}` (정상 응답) |
| `language` 빠짐 · `input_data` 안 감쌈 | 함수 실행 전 스키마 검증에서 거절 → `Error executing tool …` (JSON 아님) → 원본 변환 함수 `JSONDecodeError` |
| 교재 p.164 `subtract` | 객체 params → `-32601 Method not found` · 배열 params `[42, 23]` → **응답 없음** |
| 원본 클라이언트 | Python 3.11 `SyntaxError: f-string: unmatched '['` · 3.12 OK |
| 주석 `print` 를 풀면 | 맨 위 print 는 stdout(메시지 통로)에 섞임 · 도구 안 print 는 `MCPServer` 가 stderr 로 돌림 |
| 세션 비용 | 세션 1번 · 호출 3번 0.61초 (호출 3번은 합쳐 약 10ms) vs 호출마다 세션 2.02초 (3.3배) |
