# 필요한 모듈 / 클래스 임포트
import sys
from typing import Any
from pydantic import BaseModel, Field
from mcp.server.mcpserver import MCPServer
# print(f'필요한 모듈 / 클래스 임포트 완료')

# 도구 서버 생성 -> MCPServer 클래스 호출 -> 객체 생성
mcp_server = MCPServer(name="GreetingServer")

# 도구 함수의 입력 데이터에 사용할 전용 자료형 설정 
class GreetingInput(BaseModel):
    name: str = Field(description="인사할 사람의 이름")
    language: str = Field(description="사용할 언어 ('한국어', 'English')")

# MCPServer 클래스 -> 전용 함수() -> 데코레이터 
# 파이썬 함수를 '도구'로 변환하고 서버에 등록
# 기능 구현: @mcp_server.tool()
@mcp_server.tool() # 함수 이름 -> 도구 이름으로 등록, docstring -> 도구 설명으로 등록
def create_greeting(input_data: GreetingInput) -> dict[str, Any]:
    """
    # docstring 작성
    # 기능: 입력 받은 이름과 언어로 인사 메시지를 생성합니다.
    - 성공 시: {"result": {"greeting": ...}}
    - 실패 시: {"error": "..."}
    형태의 딕셔너리를 반환합니다.
    """
    # 함수의 기능 구현
    try: 
        # messages -> dict 자료형 -> 미리 지정된 언어(key)와 인사말(vale)의 연결
        messages = {
            "한국어": f"안녕하세요. {input_data.name}님! 만나서 반갑습니다.",
            "English": f"Hello, {input_data.name}! It's a pleasure to meet you."
        }

        # 클라이언트 입력 -> input_data -> GreetingInput 자료형: name=값 language=값
        # 사용자의 언어 입력(input_data.language)를 key로 사용하여, 'messages'에서 인사말을 찾는다
        message = messages.get(input_data.language)

        # 성공의 결과 생성
        if not message:
            # 예상된 오류 케이스 처리: 어떤 언어가 지원되는지 알려주어 사용성을 높인다
            supported_language = list(messages.keys())
            # supported_language = ["한국어","English"]
            raise ValueError(
                f"""{input_data.language}는 지원하지 않는 언어입니다.
                지원되는 언어: {supported_language}"""
            )
        else:
            # 성공 시, 정해진 프로토콜에 따라 결과 반환
            return {"result": {"greeting": message}}       

    except Exception as e:
        # 예측하지 못한 모든 에러 처리
        # 함수 실행의 결과 -> 실패 시 정해진 프로토콜에 따라 에러 반환 
        error_message=f"인사말 생성 중 오류 발생: {e}"
        return {"error": error_message}

# 서버 비동기 방식 실행
if __name__ == "__main__":
    mcp_server.run()

    


