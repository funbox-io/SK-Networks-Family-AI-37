"""🧪 재현본 — Lambda(Python) 에서 boto3 로 Amazon Bedrock 의 Claude Haiku 4.5 를 호출한다
(수업의 claude_haiku.py 는 받지 않아 교재 p.23 ~ 25 의 문법 · 화면대로 새로 작성)

- 인증 : Lambda [구성] → [환경 변수] 의 AWS_BEARER_TOKEN_BEDROCK (Bedrock API 키) 를 boto3 가 자동으로 읽는다
         (API 키 대신 Lambda 실행 역할에 bedrock:InvokeModel 권한을 주면 키 없이도 된다)
- 모델 : 서울 리전(ap-northeast-2)에서는 Claude Haiku 4.5 를 'global.' 추론 프로필 ID 로 부른다
"""
import json
import os

import boto3

REGION = os.environ.get("BEDROCK_REGION", "ap-northeast-2")
MODEL_ID = os.environ.get("BEDROCK_MODEL_ID", "global.anthropic.claude-haiku-4-5-20251001-v1:0")

# 클라이언트는 핸들러 밖에서 한 번만 만든다 (Lambda 가 실행 환경을 재사용하면 그대로 씀)
bedrock = boto3.client("bedrock-runtime", region_name=REGION)


def lambda_handler(event, context):
    # 1. 입력 데이터 추출 (event 는 테스트 이벤트 JSON 이 변환된 파이썬 dict)
    prompt = event.get("prompt", "서버리스 인프라 시스템의 핵심 장점을 한 줄로 요약해 줘.")

    # 2. Claude(Anthropic Messages) 형식의 요청 본문
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 256,
        "messages": [{"role": "user", "content": [{"type": "text", "text": prompt}]}],
    })

    # 3. 모델 호출 → 응답 본문(JSON)에서 답변 텍스트만 꺼내기
    try:
        response = bedrock.invoke_model(modelId=MODEL_ID, body=body,
                                        contentType="application/json", accept="application/json")
        response_body = json.loads(response.get("body").read())
        ai_answer = response_body.get("content")[0].get("text", "답변 추출에 실패했습니다.")
    except Exception as e:                                   # 권한 · 모델 ID · 시간 초과 등
        return {"statusCode": 500, "error": f"{type(e).__name__}: {e}"}

    # 4. 응답 반환 (콘솔 [테스트] 의 결과창에 그대로 보임)
    return {
        "statusCode": 200,
        "prompt": prompt,
        "ai_response": ai_answer,
        "usage": response_body.get("usage"),
    }
