# 2026-12-30 수업 실습 — 부트스트랩 보충 · RAG(ChromaDB) + LangGraph + Django 배포 (Docker → S3 → EC2) · 클라우드(2) Lambda + Bedrock

| 파일 | 내용 |
|---|---|
| [`bootstrap_cdn_basics.ipynb`](./bootstrap_cdn_basics.ipynb) | 보충 교재 `부트스트랩(Bootstrap)` 정리 : CDN 으로 받은 실제 파일(버전 · 크기) → **`btn` · `btn-primary`** 의 CSS 규칙과 Chromium 이 계산한 값 → **`mt-3` · `p-4`** · 여백 단계 · `!important` 실험 → **반응형 그리드** (375 / 800 / 1100px) → CSS 만으로는 드롭다운이 안 열리는 실험 |
| [`rag_langgraph_django_deploy.ipynb`](./rag_langgraph_django_deploy.ipynb) | 자료 `배포 실습 예제` 의 단계 그대로 : 일반 Django 와 비교 → 폴더 구조 → `startproject` · `startapp` · `migrate` · settings 2곳 수정 → **`build_vectordb.py`** (ChromaDB) → **LangGraph `agent.py`** (retrieve → generate) → Django 연결 · CSRF → **`runserver` + 브라우저로 확인 기준 통과** → **`docker build` · `run` · `save`** → (⏳ S3 · SSH) → 🧪 **`docker load` · `run -p 80:8000`** |
| [`cloud2_ec2_lambda_bedrock.ipynb`](./cloud2_ec2_lambda_bedrock.ipynb) | 교재 `교재17 · 34. 클라우드(2)` 정리 : EC2 배포 단계 점검 → **`exec format error` 재현**(arm64 이미지를 x86_64 에서) → 교재의 `–classic` 대시 → `aws sts get-caller-identity`(자격 증명 없음) → 최소 권한 S3 정책 → 서버리스 패턴 → botocore 가 읽는 **`AWS_BEARER_TOKEN_BEDROCK`** → 🧪 **Lambda 핸들러로 Claude Haiku 4.5 호출** (진짜 boto3 요청을 보내기 직전에 가로챔) → 교재 뼈대 코드의 오류 재현 → 동기식 / 비동기식 |
| [`lambda_bedrock/`](./lambda_bedrock/) | 🧪 Lambda 재현본 — [`lambda_function.py`](./lambda_bedrock/lambda_function.py) (boto3 `bedrock-runtime` · `global.anthropic.claude-haiku-4-5-20251001-v1:0`) · [`test_event.json`](./lambda_bedrock/test_event.json) (교재 p.27 의 테스트 이벤트) — Lambda 에디터에 그대로 붙여 쓸 수 있음 |
| [`sk_agent/`](./sk_agent/) | 🧪 **재현 프로젝트** — 자료의 폴더 구조 · 단계 · 확인 기준대로 새로 만든 고객 응대 챗봇 (Django 5.2 · LangGraph · ChromaDB · Bootstrap 5.3 · gunicorn · Dockerfile) |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 7개 — 부트스트랩 화면은 Chromium 실제 렌더링, 챗봇 화면은 실제 `runserver`, 숫자 · 글자는 노트북 실제 출력 (`anim_06` · `anim_07` 은 클라우드(2)) |

**받은 자료** — `부트스트랩보충교재.pdf` (7쪽 · 보충 교재), `배포 실습 예제.pdf` (14쪽), `클라우드교재2.pdf` (`교재17 · 34. 클라우드(2)`, 31쪽). 세 PDF 는 올리지 않았다 (클라우드 교재 p.20 화면에는 API 키 값이 찍혀 있어 옮겨 적지도 않았다). Lambda 코드 `claude_haiku.py` 도 받지 않아 [`lambda_bedrock/`](./lambda_bedrock/) 은 교재 p.23 ~ 25 대로 만든 재현본이다. 배포 실습의 **코드 파일(`agent.py` · `views.py` · `index.html` · `Dockerfile` · `requirements.txt` · `manual.txt` …)은 받지 않았다** — 그래서 `sk_agent/` 는 자료에 적힌 파일 이름 · 순서 · 확인 기준("환불 정책이 어떻게 되나요?" → "결제일로부터 7일 이내, 수강률 5% 미만 전액 환불")에 맞춰 만든 재현본이고, `data/manual.txt` 는 실습용 가상 매뉴얼이다.

**올리지 않은 것** — `chroma_db/` (`build_vectordb.py` 가 만드는 결과물 · SQLite 파일) · `db.sqlite3` · `.env` (대신 [`.env.example`](./sk_agent/.env.example)) · `cs-agent.tar` (192M). `settings.py` 의 `SECRET_KEY` 값은 가렸다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `$ 명령` | 실행한 셸 명령과 그 출력 (`<sk_agent>` 는 실험용 복사본 폴더) |
| 🧪 | 재현 — OpenAI 키 없이 `DEMO_MODE=1` (임베딩 = 글자 2~3그램 해싱, 답변 = 찾은 조각에서 질문과 가장 겹치는 줄). 그래프 · ChromaDB · Django · Docker 는 진짜로 돈다. EC2 단계는 같은 명령을 작업 공간에서 실행. Bedrock 은 boto3 의 진짜 요청을 보내기 직전에 가로채 가짜 응답 (호출 · 과금 없음) |
| ⏳ | 실행하지 않음 — conda · 실제 OpenAI 호출 · AWS 콘솔 · SSH · S3 · 실제 Lambda / Bedrock |
| `← 종료 코드 1` | 일부러 · 예상대로 난 오류 (처음 배포라 `docker stop` 할 컨테이너가 없음) |
| `📝` | 수업 자료에서 고칠 점 · 보충 |

세 노트북 모두 실제로 끝까지 실행했다 (파이썬 오류 0 · ⏳ 칸 1개만 실행 안 함). `exec format error` · `Unable to locate credentials` · `AttributeError` · `NameError` 도 일부러 낸 결과다. `403` · `400` · `405` 는 CSRF · 빈 질문 · GET 을 일부러 보낸 결과다. API 키는 쓰지 않았고 어디에도 적지 않았다.

## 실행 방법
1. 부트스트랩 노트북 : `pip install playwright` → `python -m playwright install chromium` → 인터넷 연결 상태에서 실행 (약 20초)
2. 배포 노트북 : 노트북 옆에 `sk_agent/` → `pip install -r sk_agent/requirements.txt playwright` → `python -m playwright install chromium` → Docker 가 켜져 있으면 9 · 10절까지 (약 2~3분)
3. 클라우드(2) 노트북 : `pip install boto3 awscli` → (1.1 실험은 Docker 실행 중일 때) 실행 (약 30초) · **AWS 계정 · 키 없이** 돈다 (PC 의 AWS 자격 증명도 비우고 실행)
4. 챗봇만 : `cd sk_agent` → `.env.example` 을 `.env` 로 복사해 키 입력 (키 없이 연습은 `DEMO_MODE=1`) → `python build_vectordb.py` → `python manage.py runserver` → `http://127.0.0.1:8000`
5. 정리 환경 : Python 3.13 (이미지는 3.12) · Django 5.2.20 · langgraph 1.3.6 · langchain-chroma 1.2.0 · chromadb 1.5.9 · gunicorn 27.0.1 · boto3 1.45.11 · aws-cli 1.46.3 · Docker 29.10.1 · Chromium 158 · Bootstrap 5.3.9 (CDN)

## 교재 범위
| 자료 | 쪽 | 오늘 노트 |
|---|---|---|
| `보충 교재 · 부트스트랩(Bootstrap)` | p.1~7 전체 (정의 · 특징 3가지 · `btn` · `mt-3` / `p-4` · CDN) | `bootstrap_cdn_basics` |
| `배포 실습 예제` | 1~14쪽 전체 (목표 · 비교 · 로컬 1)~24) · AWS 1)~10)) | `rag_langgraph_django_deploy` |
| `교재17 · 34. 클라우드(2)` | p.1~31 전체 (Docker 이미지 EC2 배포 p.2~12 · 생성형 AI 아키텍처 · 서버리스 p.13~14 · Bedrock API 키 p.15~17 · Lambda p.18~21 · boto3 코드 p.22~26 · 동기식 테스트 p.27~30) | `cloud2_ec2_lambda_bedrock` (EC2 단계의 실제 실행은 `rag_langgraph_django_deploy` 9 · 10절) |

## 결과 요약
| 실습 | 결과 |
|---|---|
| CDN | `bootstrap@5.3` → **5.3.9** · `bootstrap.min.css` 232,360 바이트 · 6줄 (원본 280,620 바이트 · 12,065줄) |
| `btn` · `btn-primary` | 클래스 없음 `1px 6px` 회색 → `btn` `6px 12px` 투명 → `btn-primary` 배경 `rgb(13, 110, 253)` = `#0d6efd` |
| `mt-3` · `p-4` | `margin-top 16px` · `padding 24px` · 단계 `0 · 4 · 8 · 16 · 24 · 48px` · `style="margin-top:40px"` 보다 `mt-3` 이 이김 (`!important`) |
| 반응형 그리드 | 375px → 1열 · 800px → 2열 · 1100px → 3열 (기준 576 · 768 · 992 · 1200 · 1400) |
| 드롭다운 | CSS 만 → 안 열림 · `bootstrap.bundle.min.js` 추가 → 열림 |
| settings.py | startproject 대비 `ALLOWED_HOSTS = ["*"]` · `"chatbot"` 두 곳 (+ `SECRET_KEY` 가림) |
| 벡터 저장소 | 🧪 매뉴얼 6단락 → 조각 6개 · 환불 질문에 `3. 환불` 이 가장 가까움 (거리 1.567) |
| LangGraph | `START → retrieve → generate → END` · 환불 · 수료증 · 운영 시간은 맞는 줄 · 🧪 '비밀번호를 잊어버렸어요' · '배송' 은 연습 모드 한계로 엉뚱한 줄 |
| Django | `GET /` 200 · `POST /chat/` 토큰 없이 **403** · 토큰 200 · 빈 질문 400 · `GET /chat/` 405 |
| 확인 기준 | 브라우저에서 버튼 클릭 → "결제일로부터 7일 이내, 수강률 5% 미만 전액 환불" **✅** |
| Docker | 빌드 57초 · `cs-agent:1.0` 996MB (압축 201MB) · `-p 8000:8000` 으로 같은 답 · 이미지 안에 `chroma_db/` 있고 `.env` 없음 · `cs-agent.tar` **192M** |
| 🧪 EC2 단계 | 이미지 지움 → `docker load` → `Loaded image: cs-agent:1.0` → `-p 80:8000` → `http://127.0.0.1` (포트 없이) 같은 답 |
| `exec format error` | 작업 공간 `x86_64` 에서 arm64 이미지 → `exec /usr/local/bin/python: exec format error` (종료 코드 255) · amd64 이미지 → `x86_64` |
| 교재의 `–classic` | 앞 글자가 U+2013(긴 대시) → `ls –classic` 은 이름으로 받아 `No such file` · 올바른 것은 `--classic` |
| `aws sts get-caller-identity` | 자격 증명 없음 → `Unable to locate credentials` (IAM 역할을 안 붙인 EC2 와 같은 상황) |
| Bedrock API 키 | botocore 는 서명 이름 `bedrock` → 환경 변수 **`AWS_BEARER_TOKEN_BEDROCK`** 을 읽음 |
| 🧪 Lambda 핸들러 | 테스트 이벤트 → `POST https://bedrock-runtime.ap-northeast-2.amazonaws.com/model/global.anthropic.claude-haiku-4-5-20251001-v1%3A0/invoke` · `Authorization: Bearer ****` → `statusCode 200` · `ai_response` |
| 키 · 역할 없이 | `statusCode 500` · `NoCredentialsError: Unable to locate credentials` |
| 교재 p.24 뼈대 | `response = client.invoke_model` → `AttributeError` · `result_text` → `NameError` |
