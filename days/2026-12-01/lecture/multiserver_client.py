# 작업 흐름: 사용자 요청 -> supervisor_node(검색 여부 분류 및 다음 작업 순서 지시) -> research_node(검색 도구 실행)
# -> supervisor_node -> report_node(보고서 작성 도구) -> END

# 필요한 라이브러리 / 모듈 / 클래스 / 함수 임포트
import os
import sys
import asyncio
import json
from functools import partial
from typing import Annotated, Any, Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from langchain.mcp import MCPAdapter
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

# 환경 설정

## 실행 파일 폴더 경로 가져오기
file_path=os.path.abspath(__file__)
# print(f'현재 실행 파일 경로: {file_path}')
folder_path = os.path.dirname(file_path)
# print(f'현재 실행 파일의 폴더 경로: {folder_path}')

## OpenAI API Key 가져오기
env_file_path = os.path.join(folder_path, ".env")
load_dotenv(env_file_path)

# 다중 MCP 서버 환경에서 접두사({서버이름}_{도구명})를 안전하게 처리하여 도구를 찾는 함수
def get_tool(tool_map: dict[str, Any], server_name: str, tool_name: str) -> Any:
    """
    # 기능: MCPAdapter에 2개 이상의 서버를 연결하면 도구 이름이 '{server_name}_{tool_name}'으로
    자동 접두사가 붙는다. 접두사가 붙은 이름을 먼저 찾고, 없으면 원래 이름으로 조회한다.
    """
    prefixed_name = f"{server_name}_{tool_name}"
    ## 연결된 도구 서버가 2개 이상일 때,
    if prefixed_name in tool_map:
        return tool_map[prefixed_name]
    ## 연결된 도구 서버가 1개일 때
    if tool_name in tool_map:
        return tool_map[tool_name]
    raise KeyError(
        f"도구를 찾을 수 없습니다, 입력한 키: {prefixed_name} 또는 {tool_name}"
    )
    
# 그래프 상태 정의
class AgentState(BaseModel):
    # 대화 메시지 누적 기능
    messages: Annotated[list[BaseMessage], add_messages] = []
    # 검색 결과값 저장
    research_raw: str = ""
    # 다음 단계 지정 -> Literal 클래스 -> 특정 몇 가지 값만 지정 -> 지정된 경우 중 하나의 값만 허용
    next_step: Literal["research", "report", "end"] = "research"


# 그래프 노드 함수 정의

## 1. supervisor_node 정의: PydanticAI Agent(llm 포장)를 사용하여 다음 단계를 결정
async def supervisor_node(state: AgentState) -> dict:
    print("[Node: Supervisor] PydanticAI Agent가 워크플로우를 분석 중...")
    print('-'*80)

    # 사용자 질문 추출
    # state -> messages=[] research_raw="" next_step="research"
    if state.messages:
        msg = state.messages[-1].content
    else:
        msg="시작"

    # PydanticAI Agent 실행


## 2. research_node 정의: 'MarketResearchExpert' 서버 -> 도구 -> conduct_market_research 함수 실행


## 3. report_node 정의: 'ReportWritingExpert' 서버 -> 도구 -> write_final_report 함수 실행


# 라우팅 함수



# main 함수 정의
async def main():

    """
    1. "command": sys.executable의 기능
        1) 현재 가상 환경의 파이썬을 사용해 'tool_server_architecture.py' 도구 서버를 활성화한다.
        2) 도구 서버를 클라이언트와 동일한 환경에서 실행하여 환경의 차이로 인한 오류를 방지한다
    2. 실행할 도구 서버 파일 -> "args"의 값(value)
    """

    # client(서버 관리자) 생성 시 필요한 입력값 설정 -> dict -> 최상위 키:"mcpServers"      
    mcp_config={
        "mcpServers":{
            "MarketResearchExpert": {
                # 서버와 클라이언트(multiserver_client.py)를 동일한 환경에서 실행 설정
                "command": sys.executable,
                # 서버 파일의 경로 설정
                "args": [os.path.join(folder_path, "market_research_server.py")]
            },
            "ReportWritingExpert": {
                # 서버와 클라이언트(multiserver_client.py)를 동일한 환경에서 실행 설정
                "command": sys.executable,
                # 서버 파일의 경로 설정
                "args": [os.path.join(folder_path, "report_writing_server.py")]
            }
        }
    }

    # try ... except 구문 작성
    try:
        # async with 구문 -> MCPAdapter 클래스 호출 -> client(서버 관리자) 생성     
        async with MCPAdapter(mcp_config) as client:
                     
            # 도구 목록(list) 생성: "server_name"_"tool_name"
            # 예시: 'MarketResearchExpert_conduct_market_research'
            tools = await client.list_tools() 
            # print(f'도구 목록: \n{tools}')

            # 도구 목록 -> 도구 목록 사전(dict) -> 도구 이름을 '키', 도구 자체를 '값'으로 하는 딕셔너리

            ## 도구 목록을 생성할 빈 리스트 생성
            tool_map = {} 

            ## for문 -> tools(리스트)에서 도구 정보를 하나씩 꺼내보자
            for tool in tools:
                ### 도구의 이름(tool.name) -> 키(key), 도구 자체(tool) -> 값(value) => 딕셔너리 생성  
                tool_map[tool.name] = tool 

            print(f'도구 목록 사전: \n{tool_map}')
            


    except Exception as e:
        print(f"MCP 연결 실패: {str(e)}")

# 메인 실행
if __name__ == "__main__":
    asyncio.run(main())


    







