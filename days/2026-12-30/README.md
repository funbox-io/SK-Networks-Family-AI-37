---
day: 079
date: 2026-12-30
weekday: 수
week: 18
phase: AI 활용 애플리케이션 개발
title: 부트스트랩 보충 (CDN · btn · mt-3 / p-4 · 반응형 그리드) + RAG(ChromaDB) · LangGraph · Django 고객 응대 챗봇 배포 — Docker 이미지 · docker save / load · S3 · EC2 · -p 80:8000 + 클라우드(2) — exec format error · IAM 역할 · 서버리스 Lambda + Bedrock(Claude Haiku 4.5) · boto3
tags: bootstrap, bootstrap-5.3, cdn, jsdelivr, minified-css, btn, btn-primary, css-variables, utility-classes, spacing, rem, important, grid, breakpoints, responsive, dropdown, bootstrap-bundle-js, playwright, getcomputedstyle, rag, chromadb, vector-db, embeddings, text-splitter, langgraph, stategraph, retrieve, generate, langchain-chroma, openai, django, startproject, startapp, allowed-hosts, csrf, jsonresponse, fetch, gunicorn, docker, dockerfile, dockerignore, docker-build, docker-run, docker-save, docker-load, env-file, aws, s3, iam-role, ec2, security-group, ssh, elastic-ip, deployment, exec-format-error, aws-cli, sts, least-privilege, serverless, lambda, lambda-handler, amazon-bedrock, bedrock-api-key, aws-bearer-token-bedrock, boto3, invoke-model, claude-haiku-4-5, inference-profile, synchronous-invocation
---

# Day 079 · 2026-12-30 (수)

`AI 활용 애플리케이션 개발` · 18주차

> **한 줄 요약** — 두 가지를 정리했다.
>
> **부트스트랩 보충** — CDN `<link>` 한 줄(`bootstrap@5.3` → 오늘은 **5.3.9**)로 클래스만 붙여 화면을 꾸민다. Chromium 에서 재 보니 `btn btn-primary` 는 여백 `6px 12px` · 배경 `#0d6efd`, `mt-3` · `p-4` 는 `16px` · `24px` 였다. 같은 카드 6개가 화면 375 / 800 / 1100px 에서 1 · 2 · 3열로 바뀌었고, CSS 만 연결하면 드롭다운은 열리지 않았다.
>
> **RAG + LangGraph + Django 배포** — 매뉴얼을 ChromaDB 에 넣고(`build_vectordb.py`), `views.py` 는 요청만 중계하고 검색 · 답변은 LangGraph(`retrieve → generate`)가 맡는 고객 응대 챗봇을 만들었다. 🧪 수업 코드는 받지 않아 자료의 구조대로 재현했고, 키 없이 연습 모드로 돌렸다. 브라우저에서 '환불 정책이 어떻게 되나요?' 를 누르자 확인 기준 **"결제일로부터 7일 이내, 수강률 5% 미만 전액 환불"** 이 나왔다. 이어서 `docker build`(996MB) → `docker save`(**192M** `.tar`) → 🧪 이미지를 지운 뒤 `docker load` → `-p 80:8000` 으로 포트 없이 접속되는 EC2 단계까지 실행했다. S3 · SSH 는 ⏳.
>
> **클라우드(2)** — 교재의 Apple Silicon 경고대로 x86_64 에서 arm64 이미지를 돌리자 **`exec format error`** 가 났고, 교재의 `–classic` 은 하이픈 2개가 아닌 **긴 대시(U+2013)** 라 옵션으로 인식되지 않았다. 자격 증명이 없으면 `aws sts get-caller-identity` 가 `Unable to locate credentials` 로 멈췄다(IAM 역할이 없는 EC2). 서버리스 실습은 🧪 Lambda 핸들러를 재현해, boto3 가 Bedrock 에 보낼 **`POST …/model/global.anthropic.claude-haiku-4-5-20251001-v1:0/invoke` · `Authorization: Bearer ****`** 요청을 보내기 직전에 가로채 확인했다 — botocore 는 환경 변수 **`AWS_BEARER_TOKEN_BEDROCK`** 으로 키를 읽는다. 📝 교재 p.20 화면에는 API 키 값이 그대로 찍혀 있다.

📂 실습 노트북
- [`lecture/bootstrap_cdn_basics.ipynb`](./lecture/bootstrap_cdn_basics.ipynb) — CDN 으로 받은 파일 · `btn` / `btn-primary` 규칙과 계산값 · `mt-3` / `p-4` · `!important` · 반응형 그리드 · CSS 만으로는 안 되는 드롭다운
- [`lecture/rag_langgraph_django_deploy.ipynb`](./lecture/rag_langgraph_django_deploy.ipynb) — 일반 Django 와 비교 · 프로젝트 만들기 · ChromaDB · LangGraph · Django 연결(CSRF) · 로컬 확인 기준 · Docker build / run / save · (⏳ S3 · SSH) · 🧪 load / run -p 80
- [`lecture/cloud2_ec2_lambda_bedrock.ipynb`](./lecture/cloud2_ec2_lambda_bedrock.ipynb) — 클라우드(2) : EC2 배포 점검(`exec format error` · `–classic` · `sts get-caller-identity` · 최소 권한) · 서버리스 패턴 · Bedrock API 키 · 🧪 Lambda 핸들러 → Claude Haiku 4.5 요청 · 동기식 / 비동기식

📊 실습 프로젝트 → [`lecture/sk_agent/`](./lecture/sk_agent/) — 🧪 재현본: [`chatbot/agent.py`](./lecture/sk_agent/chatbot/agent.py) · [`build_vectordb.py`](./lecture/sk_agent/build_vectordb.py) · [`chatbot/views.py`](./lecture/sk_agent/chatbot/views.py) · [`index.html`](./lecture/sk_agent/chatbot/templates/chatbot/index.html) · [`Dockerfile`](./lecture/sk_agent/Dockerfile) · [`data/manual.txt`](./lecture/sk_agent/data/manual.txt) (가상 매뉴얼)
📊 Lambda 재현본 → [`lecture/lambda_bedrock/lambda_function.py`](./lecture/lambda_bedrock/lambda_function.py) · [`test_event.json`](./lecture/lambda_bedrock/test_event.json) (🧪 수업 `claude_haiku.py` 는 받지 않음)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 7개** (부트스트랩 화면은 Chromium 실제 렌더링, 챗봇은 실제 `runserver` 화면, 숫자 · 글자는 노트북 실제 출력)
📖 교재 → `보충 교재 · 부트스트랩(Bootstrap)` **p.1~7 전체** · `배포 실습 예제` **1~14쪽 전체** · `교재17 · 34. 클라우드(2)` **p.1~31 전체**
⚙️ **설치 · 실행** — 부트스트랩: `pip install playwright` → `python -m playwright install chromium` (인터넷 필요). 배포: `pip install -r sk_agent/requirements.txt playwright` → Docker 실행 중이면 9 · 10절까지. 챗봇만: `.env.example` → `.env`(키 · 또는 `DEMO_MODE=1`) → `python build_vectordb.py` → `python manage.py runserver`

> **받은 자료** — `부트스트랩보충교재.pdf`(7쪽), `배포 실습 예제.pdf`(14쪽), `클라우드교재2.pdf`(31쪽). 세 PDF 는 올리지 않았다. 배포 실습과 Lambda 의 코드 파일은 받지 않아, 자료의 구조 · 단계대로 [`sk_agent/`](./lecture/sk_agent/) · [`lambda_bedrock/`](./lecture/lambda_bedrock/)를 새로 만들었다.

> **출력 표시** — `$ 명령` 과 출력 · 🧪 키 없는 연습 모드(해싱 임베딩 + 줄 고르기) · 작업 공간에서 실행한 EC2 명령 · 보내기 직전에 가로챈 Bedrock 요청 · ⏳ 실행하지 않음(conda · OpenAI · AWS 콘솔 · SSH · S3 · 실제 Lambda / Bedrock) · `📝` 고칠 점 · 보충

---

## 1. 부트스트랩 — CDN 한 줄과 클래스 (보충 교재 p.3 ~ 6)

```html
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3/dist/css/bootstrap.min.css" rel="stylesheet" />
<button type="button" class="btn btn-primary">제출하기</button>
<div class="mt-3 p-4">위쪽 마진과 안쪽 패딩이 적용된 영역</div>
```

![부트스트랩 클래스](./lecture/images/anim_01_bootstrap_classes.gif)

🎬 같은 `<button>` · `<div>` 에 클래스를 하나씩 붙일 때의 Chromium 실제 화면과 계산된 값이다. 버튼은 `1px 6px`(기본) → `6px 12px`(`btn`) → 배경 `rgb(13, 110, 253)`(`btn-primary`) 으로, div 는 `margin-top 16px`(`mt-3`) · `padding 24px`(`p-4`) 로 바뀐다.

| 확인 | 결과 |
|---|---|
| `bootstrap@5.3` 으로 받은 파일 | **5.3.9** · 232,360 바이트 · 6줄 (압축 안 한 원본은 12,065줄) |
| `.btn` · `.btn-primary` 실제 규칙 | `padding: var(--bs-btn-padding-y) var(--bs-btn-padding-x)` · `--bs-btn-bg: #0d6efd` |
| `.mt-3` · `.p-4` | `margin-top:1rem!important` · `padding:1.5rem!important` |
| 여백 단계 `mt-0 ~ mt-5` | `0 · 4 · 8 · 16 · 24 · 48px` |

- 📝 5.3 의 실제 `.btn` 은 **CSS 변수**를 거친다. 슬라이드의 `padding: 0.375rem 0.75rem` 은 그 기본값을 풀어 쓴 것이라 결과(`6px 12px`)는 같다. `btn-primary` 는 색 변수만 바꾸므로 `btn` 과 함께 써야 한다.
- 📝 유틸리티에는 `!important` 가 붙어 있어 `style="margin-top:40px"` 보다 `mt-3`(16px)이 이긴다.
- 📝 `@5.3` 은 5.3.x 최신판으로 바뀌어 온다. 배포 때는 `bootstrap@5.3.9` 처럼 **정확한 버전**을 적고 `integrity` 를 붙이는 것이 안전하다. 슬라이드 머리글 `Famiy` 는 `Family` 오타.

## 2. 반응형 그리드와 JS 가 필요한 컴포넌트 (보충 교재 p.3)

![반응형 그리드](./lecture/images/anim_02_responsive_grid.gif)

🎬 `col-12 col-md-6 col-lg-4` 카드 6개를 브라우저 너비 375 · 650 · 800 · 1100px 에서 찍은 실제 화면이다. 576 · 768 · 992px 기준을 넘을 때마다 한 줄에 1 → 1 → 2 → 3개가 된다.

- 한 줄은 12칸이다. `col-md-6` = 768px 이상에서 6칸(50%), `col-lg-4` = 992px 이상에서 4칸(33%).
- 📝 CSS `<link>` 만으로는 드롭다운이 **열리지 않았다**. `bootstrap.bundle.min.js` 를 더하자 열렸다. 모달 · 접히는 navbar · 툴팁도 JS 가 필요하다.

## 3. 배포 실습 — 일반 Django 와 무엇이 다른가 (자료 1 ~ 2)

| 비교 | 일반 Django 웹 서비스 | 이번 실습 |
|---|---|---|
| 데이터 저장소 | `models.py` → `migrate` → SQLite / MySQL | `build_vectordb.py` → **ChromaDB `chroma_db/`** (Django DB 미사용) |
| 핵심 로직 | `views.py` 의 ORM 조회 · 저장 | `views.py` 는 중계만, 검색 · 추론은 **`chatbot/agent.py` (LangGraph)** |
| 찾는 방법 | 조건이 맞는 행 | 질문과 가까운 조각(벡터 유사도) |
| 배포 | — | Docker 이미지 → `.tar` → S3 → EC2 |

```
sk_agent/
├── data/manual.txt          ├── build_vectordb.py    ├── requirements.txt
├── chroma_db/ (만들어짐)     ├── manage.py            ├── Dockerfile
├── config/ settings.py · urls.py                      ├── .dockerignore
└── chatbot/ agent.py · urls.py · views.py · templates/chatbot/index.html        └── .env (올리지 않음)
```

- `startproject` 그대로와 비교하면 settings 에서 바뀐 곳은 `ALLOWED_HOSTS = ["*"]` 와 `"chatbot"` 두 곳이다. 저장소에 올리면서 `SECRET_KEY` 값도 가렸다.
- 📝 '**Django DB 미사용**' 이어도 `migrate` 하면 `db.sqlite3` 가 생긴다(관리자 · 세션). 챗봇은 DB 를 읽지 않아서 이미지에서 빼도 동작한다.
- 📝 `ALLOWED_HOSTS = ["*"]` 에 기본값 `DEBUG = True` 그대로 인터넷에 열면 오류 화면(코드 · 설정)이 누구에게나 보인다. 실습 뒤에는 `DEBUG = False` 로 바꾸고 실제 IP 로 좁힌다.

## 4. RAG — ChromaDB 와 LangGraph 에이전트 (자료 3-11 ~ 3-13)

```python
g = StateGraph(AgentState)             # question → docs → answer
g.add_node("retrieve", retrieve)       # ChromaDB 에서 가까운 조각 3개
g.add_node("generate", generate)       # [매뉴얼] 만 근거로 답 (🧪 연습 모드 : 질문과 가장 겹치는 줄)
g.add_edge(START, "retrieve"); g.add_edge("retrieve", "generate"); g.add_edge("generate", END)
```

![RAG 흐름](./lecture/images/anim_03_rag_flow.gif)

🎬 '환불 정책이 어떻게 되나요?' 가 `retrieve` 와 `generate` 를 지나는 과정이다. `retrieve` 는 가까운 조각 3개(`3. 환불` 1.567 · 머리말 1.715 · `4. 수강` 1.792)를 찾고, `generate` 가 '환불 정책' 줄을 골라 답으로 돌려준다.

| 질문 | 🧪 연습 모드 답변 |
|---|---|
| 환불 정책이 어떻게 되나요? | 환불 정책: 결제일로부터 7일 이내, 수강률 5% 미만 전액 환불 ✅ |
| 수료증은 어떻게 받나요? | 수강률 80% 이상이면 마이페이지에서 PDF 로 ✅ |
| 비밀번호를 잊어버렸어요 | '비밀번호 찾기' 대신 '계정 잠금' 줄 ✗ (글자 겹침만 보는 한계) |
| 배송은 얼마나 걸려요? | 매뉴얼에 없는데 '부분 환불' 줄 ✗ → 실제 LLM 은 프롬프트의 '매뉴얼에 없으면 고객센터로' 규칙이 거름 |

- 📝 `build_vectordb.py` 는 매뉴얼이 바뀔 때마다 다시 실행해야 한다. 만들 때와 찾을 때는 **같은 임베딩 모델**을 써야 한다. 채팅 모델 기본값은 `gpt-6-luna` 다(`gpt-5-nano` 는 2026-12-11 지원 종료).

## 5. Django 연결 · 로컬 확인 기준 (자료 3-14 ~ 3-21)

![챗봇 화면](./lecture/images/anim_04_chat_screen.gif)

🎬 `runserver` 로 띄운 챗봇 화면에서 자주 묻는 질문 버튼 3개를 차례로 누른 실제 브라우저 화면이다. 부트스트랩 `navbar` · `card` · `btn-outline-primary` · `input-group` · `alert` 를 썼다.

| 요청 | 결과 |
|---|---|
| `GET /` | 200 · 부트스트랩 CDN 연결 |
| `POST /chat/` (CSRF 토큰 없이) | **403** |
| `POST /chat/` (`X-CSRFToken`) | 200 · 환불 답변 |
| 빈 질문 · `GET /chat/` | 400 · 405 |
| 브라우저에서 버튼 클릭 | 확인 기준 문장 **✅** (`POST /chat/ 200`) |

- 📝 자료에는 `urls.py` · `views.py` · `index.html` 의 내용이 없다(파일 이름만 있음). 재현본을 참고한다. JS 로 POST 할 때 **CSRF 토큰**을 빠뜨리면 `403` 이 난다.

## 6. Docker — 이미지 · 컨테이너 · `.tar` (자료 3-22 ~ 3-24)

```bash
docker build -t cs-agent:1.0 .                                              # 57초 · 996MB (압축 201MB)
docker run -d -p 8000:8000 --env-file .env --name cs-agent-local cs-agent:1.0
docker save -o cs-agent.tar cs-agent:1.0                                    # 192M
```

- 이미지 안의 `/app` 에는 코드와 `chroma_db/` 가 있고 **`.env` 는 없다**. `.dockerignore` 가 막았고, 키는 실행할 때 `--env-file` 로만 들어간다.
- 📝 Apple Silicon Mac 에서는 자료대로 `--platform linux/amd64` 를 붙인다(EC2 가 Graviton(arm64)이면 반대). 빌드 **전에** `chroma_db/` 를 만들어야 이미지에 들어간다. 재현본은 `runserver` 대신 **gunicorn** 으로 띄운다.

## 7. AWS — S3 → EC2 → 80번 포트 (자료 4)

![배포 흐름](./lecture/images/anim_05_deploy_pipeline.gif)

🎬 로컬 PC → `docker build` → 로컬 `run` → `docker save` → S3(⏳) → EC2 `docker load` → `run -p 80:8000` → 브라우저까지의 흐름이다. 크기 · 포트 · 답변은 노트북 실제 출력이고, EC2 칸은 같은 명령을 작업 공간에서 실행한 🧪 결과다.

```bash
ssh -i ai-key.pem ubuntu@<EC2_퍼블릭_IP>
cat > ~/cs-agent.env << 'EOF'          # Day 076 의 here document ('EOF' 라 $ 가 그대로)
OPENAI_API_KEY=sk-본인의_OpenAI_API_키_입력
EOF
chmod 600 ~/cs-agent.env
aws s3 cp s3://버킷명/cs-agent.tar ./cs-agent.tar
docker load -i cs-agent.tar             # 🧪 Loaded image: cs-agent:1.0
docker run -d -p 80:8000 --env-file ~/cs-agent.env --name cs-agent-app cs-agent:1.0   # 🧪 0.0.0.0:80->8000/tcp
```

- 🧪 작업 공간에서 이미지를 지운 뒤 `.tar` 로 복원하고 `-p 80:8000` 으로 띄우자 **포트 없이** `http://127.0.0.1` 로 같은 답이 왔다. 처음 배포라 `docker stop cs-agent-app` 은 `No such container` 가 났다.
- 📝 '1) **WS** S3' → **AWS** S3 오타.
- 📝 EC2 에서 `aws s3 cp` 를 쓰려면 **S3 읽기 IAM 역할**을 EC2 에 붙인다(목표의 IAM). **보안 그룹 인바운드 TCP 80** 도 열어야 한다.
- 📝 `ai-key.pem` 은 `chmod 400` 을 해 둔다. `docker` 를 sudo 없이 쓰려면 `sudo usermod -aG docker ubuntu` 후 **다시 접속**한다(Day 076).
- 📝 퍼블릭 IP 는 인스턴스를 껐다 켜면 바뀐다(탄력적 IP). 자료의 `16.178.72.11` 은 강사 서버 주소다.
- 📝 `--restart unless-stopped` 를 붙이면 재부팅 뒤에도 살아 있다. 이 구성은 HTTP 라 암호화되지 않는다.
- 📝 Windows 에서 만든 `.env` 가 CRLF 면 키 끝에 `\r` 이 붙어 인증이 실패한다. 자료의 'LF 설정' 이 그 이유다.


## 8. 클라우드(2) — Docker 이미지 EC2 배포 점검 (교재17 p.2 ~ 11)

교재의 흐름 `docker save → S3 업로드 → EC2 에서 IAM 역할로 내려받기 → docker load → docker run -p 80:5000 → 브라우저` 는 6 · 7절에서 챗봇 이미지로 실제로 해 본 것과 같다 (교재 예는 `flask-docker:1.0`).

![플랫폼 불일치](./lecture/images/anim_07_platform_mismatch.gif)

🎬 작업 공간(`x86_64`)에서 arm64 이미지를 실행하면 `exec /usr/local/bin/python: exec format error`(종료 코드 255), amd64 이미지는 바로 `x86_64` — 교재가 말한 Apple Silicon 이미지 문제를 반대 방향으로 재현한 실제 출력.

| 실험 | 결과 |
|---|---|
| 교재 `sudo snap install aws-cli –classic` | 앞 글자가 **U+2013(긴 대시)** → 셸은 옵션이 아닌 이름으로 받음 (`ls –classic` → `No such file`) → **`--classic`** |
| `aws sts get-caller-identity` (자격 증명 없음) | `Unable to locate credentials` — IAM 역할을 안 붙인 EC2 와 같음. 역할이 있으면 `assumed-role/<역할>/<인스턴스>` |
| `AmazonS3FullAccess` 대신 | 버킷 하나의 `s3:ListBucket` · `s3:GetObject` 만 (최소 권한 정책 JSON) |

- 📝 업로드한 파일은 `flask-docker.tar` 인데 확인 기준 · 정리(p.5 · p.11)는 `flask-app.tar` — `flask-docker.tar` 로 통일.
- 📝 교재의 버킷 이름에는 강사 **계정 번호**가 들어 있다. `-p 80:5000` 이면 보안 그룹은 80 만 열면 되고, EC2 는 중지해도 디스크 요금이 남는다(안 쓰면 종료).

## 9. 클라우드(2) — 서버리스 Lambda + Bedrock (교재17 p.13 ~ 30)

`[유저] → [AWS Lambda] → (boto3) → [Amazon Bedrock]` — 서버를 켜 두지 않고, 요청이 올 때만 코드가 실행된다.

| 단계 | 교재 | 확인 · 📝 |
|---|---|---|
| Bedrock API 키 | 콘솔 → [API 키] → 장기 키 생성 → 복사 | 📝 AWS 문서상 장기 키는 **탐색용만**, 운영은 단기 키(≤ 12시간) 또는 **IAM 역할** · p.20 화면에 **키 값이 찍혀 있음** → 비활성화 · 재설정 대상 |
| Lambda 함수 | `ai-agent-trigger` · Python 3.13 · 제한 시간 3초 → 30초 · 환경 변수 `AWS_BEARER_TOKEN_BEDROCK` | botocore 가 서명 이름 `bedrock` → 이 환경 변수를 읽는 코드 확인 · 📝 제목의 'Python 3.12' 와 다름 |
| 코드 | `boto3.client("bedrock-runtime")` → `invoke_model()` → `content[0]["text"]` | 🧪 [`lambda_function.py`](./lecture/lambda_bedrock/lambda_function.py) 재현 · 📝 서울은 **`global.anthropic.claude-haiku-4-5-20251001-v1:0`** (추론 프로필 ID 필요) · 이름은 **Claude Haiku 4.5** |
| 테스트 | 동기식 · `{"type": "bedrock", "prompt": "2027년 취업 성공의 …"}` → `ai_response` | 🧪 `statusCode 200` · `ai_response` 반환 · 비동기식(Event)은 202 만 |

![Lambda → Bedrock](./lecture/images/anim_06_lambda_bedrock.gif)

🎬 테스트 이벤트가 `lambda_handler` → boto3 요청(`POST bedrock-runtime.ap-northeast-2.amazonaws.com/model/global.anthropic.claude-haiku-4-5-20251001-v1%3A0/invoke`, `Authorization: Bearer ****`) → Bedrock(재현 : 가짜 응답) → `content[0].text` → 반환값 `ai_response` 로 가는 길.

- 🧪 키도 IAM 역할도 없으면 `NoCredentialsError: Unable to locate credentials` → 재현본은 `statusCode 500` 으로 돌려준다.
- 📝 교재 p.24 뼈대의 `response = client.invoke_model` 은 괄호 · 인자가 없어 `AttributeError`, `result_text` 는 정의되지 않아 `NameError` 가 난다. 반환 키도 뼈대는 `answer`, 확인 기준은 `ai_response` 로 다르다.
- 📝 Lambda 는 실행 역할의 임시 자격 증명을 자동으로 받으므로 `bedrock:InvokeModel` 권한만 주면 API 키 없이 호출할 수 있다. 인터넷에서 부르려면 함수 URL · API Gateway 가 필요하다.

---

## 정리

| 주제 | 기억할 것 |
|---|---|
| 부트스트랩 적용 | `<head>` 에 CDN CSS 한 줄 (+ 움직이는 컴포넌트는 `bundle.min.js`) · 배포는 정확한 버전 |
| 클래스 | 컴포넌트(`btn` + `btn-primary`) · 유틸리티(`mt-3` = 16px · `p-4` = 24px · `!important`) · 그리드(12칸 · md 768 · lg 992) |
| RAG 구조 | 매뉴얼 → 조각 → 임베딩 → ChromaDB / 질문 → 가까운 조각 → LLM 이 근거로 답 |
| LangGraph | `StateGraph` · `retrieve → generate` · 상태에 question · docs · answer |
| Django 역할 | `views.py` 는 중계 · CSRF 토큰 · `ALLOWED_HOSTS` · 배포 때 `DEBUG = False` |
| Docker | `Dockerfile` · `.dockerignore`(`.env` 제외) · `build` → `run -p 호스트:컨테이너` → `save` / `load` · 키는 `--env-file` |
| AWS | S3(파일 전달) · IAM 역할(권한) · EC2(실행) · 보안 그룹 80 · `-p 80:8000` |
| 플랫폼 | 이미지는 CPU 종류별 — Apple Silicon 은 `--platform linux/amd64` · 안 맞으면 `exec format error` |
| 서버리스 | Lambda(요청 때만 실행) + Bedrock(FM 을 API 로) + boto3 · 인증은 IAM 역할 또는 `AWS_BEARER_TOKEN_BEDROCK` · 서울의 Haiku 4.5 는 `global.` 프로필 |

## 🔁 복습

**수업 자료에서 고친 부분 (📝)**
- [x] 보충 교재 p.3 : 'HTML, CSS, JavaScript 로 작성' → CSS 는 Sass 로 작성해 빌드 · 동작은 JS · jQuery 없음 / 문체 '~다' · '~습니다' 섞임
- [x] 보충 교재 p.4 : `.btn` 실제 규칙은 CSS 변수 · `btn-primary` 는 `btn` 과 함께
- [x] 보충 교재 p.6 : `@5.3` 은 최신 5.3.x(5.3.9) → 배포는 정확한 버전 + `integrity` · 드롭다운 등은 `bundle.min.js` 필요
- [x] 보충 교재 머리글 : `Famiy` → `Family`
- [x] 배포 자료 2 : Django DB 미사용이어도 `migrate` 로 `db.sqlite3` 생성
- [x] 배포 자료 3-14 : `ALLOWED_HOSTS = ["*"]` + `DEBUG = True` 는 실습용
- [x] 배포 자료 3-16 ~ 19 : 파일 내용 없음 → 재현본 · JS POST 는 CSRF 토큰
- [x] 배포 자료 4-1 : WS → **AWS** S3
- [x] 배포 자료 4-2 · 4-5 : 키 `chmod 400` · EC2 IAM 역할 · 보안 그룹 80 · Docker 그룹 후 재접속
- [x] 배포 자료 4-7 · 4-10 : 컨테이너 이름 `cs-agent-app` · 처음엔 `No such container` · IP 는 본인 것(탄력적 IP)
- [x] 클라우드(2) p.6 : `–classic`(긴 대시) → `--classic`
- [x] 클라우드(2) p.5 · p.11 : `flask-app.tar` → `flask-docker.tar` · p.3 `AmazonS3FullAccess` → 최소 권한
- [x] 클라우드(2) p.15 ~ 20 : 장기 API 키는 탐색용만 · 'google keep' 대신 안전한 보관소 · 화면에 찍힌 키는 비활성화 · 재설정
- [x] 클라우드(2) p.18 · p.22 : 'Create an Event Function' → [함수 생성] · Python 3.13 / 3.12 통일
- [x] 클라우드(2) p.22 ~ 25 : Claude 4.5 Haiku → **Claude Haiku 4.5** · 서울은 `global.` 추론 프로필 ID · 주석의 'Claude 3 Haiku'
- [x] 클라우드(2) p.24 · p.29 : 뼈대의 `invoke_model` 괄호 · `result_text` · 반환 키 `answer` ↔ `ai_response`

**직접 해본 것**
- CDN 파일을 직접 받아 버전 · 크기 · 실제 CSS 규칙을 확인했다. Chromium `getComputedStyle()` 로 px · 색을 재고, `!important` 와 인라인 style 을 비교했다
- 화면 너비 3가지에서 카드 열 수를 세고, 드롭다운을 CSS 만 / JS 포함으로 비교했다
- 자료 구조대로 `sk_agent/` 를 재현했다 : 가상 매뉴얼 → ChromaDB → LangGraph → Django → Chromium 으로 확인 기준을 통과했다
- `docker build` · `run` · `save` 를 한 뒤, 이미지를 지우고 `load` 해서 `-p 80:8000` 으로 다시 띄웠다. 이미지 안에 `.env` 가 없는 것도 확인했다
- arm64 이미지로 `exec format error` 를 재현하고, 교재의 대시 글자 코드 · 자격 증명 없는 `aws sts get-caller-identity` 를 확인했다
- Lambda 핸들러를 재현해, boto3 가 만든 Bedrock 요청(URL · `Bearer` 머리글 · 본문)을 보내기 직전에 가로채 보고 교재 뼈대 코드의 오류를 재현했다

**막혔던 부분 / 질문**
- [ ] 진짜 OpenAI 임베딩 · `gpt-6-luna` 로 바꾸면 '비밀번호를 잊어버렸어요' · '배송' 질문에 제대로 답할까? (⏳ 키가 있을 때)
- [ ] 대화 기억(Day 075 의 체크포인터)을 붙이면 '그럼 7일이 지나면요?' 같은 이어지는 질문도 될까?
- [ ] 이미지가 996MB 인데, 다단계 빌드 · 더 작은 기반 이미지로 얼마나 줄일까?
- [ ] S3 에 `.tar` 를 올리는 대신 ECR(이미지 저장소)에 `docker push` 하면 무엇이 편해질까?
- [ ] 챗봇(`sk_agent`)의 LLM 을 OpenAI 대신 Bedrock 의 Claude Haiku 4.5 로 바꾸면 EC2 에 키 없이 IAM 역할만으로 될까? (⏳)
- [ ] Lambda 에 함수 URL 을 붙여 챗봇 화면에서 바로 부르면 CORS · 인증은 어떻게 할까?

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- Bootstrap 5.3 — [시작하기 (CDN)](https://getbootstrap.com/docs/5.3/getting-started/introduction/) · [버튼](https://getbootstrap.com/docs/5.3/components/buttons/) · [여백(Spacing)](https://getbootstrap.com/docs/5.3/utilities/spacing/) · [그리드](https://getbootstrap.com/docs/5.3/layout/grid/) · [화면 너비 기준(Breakpoints)](https://getbootstrap.com/docs/5.3/layout/breakpoints/) · [jsDelivr 의 bootstrap 패키지](https://www.jsdelivr.com/package/npm/bootstrap)
- RAG · LangGraph — [LangGraph 개요](https://docs.langchain.com/oss/python/langgraph/overview) · [LangChain 의 Chroma 연동](https://docs.langchain.com/oss/python/integrations/vectorstores/chroma) · [Chroma 문서](https://docs.trychroma.com/) · [OpenAI 임베딩 안내](https://developers.openai.com/api/docs/guides/embeddings) · [OpenAI 지원 종료 목록](https://developers.openai.com/api/docs/deprecations)
- Django — [AJAX 와 CSRF](https://docs.djangoproject.com/en/5.2/howto/csrf/) · [배포 점검표 (DEBUG · ALLOWED_HOSTS · SECRET_KEY)](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/) · [gunicorn](https://gunicorn.org/)
- Docker — [Dockerfile](https://docs.docker.com/reference/dockerfile/) · [빌드 컨텍스트 · `.dockerignore`](https://docs.docker.com/build/concepts/context/) · [`docker save`](https://docs.docker.com/reference/cli/docker/image/save/) · [`docker load`](https://docs.docker.com/reference/cli/docker/image/load/) · [다중 플랫폼 빌드](https://docs.docker.com/build/building/multi-platform/) · [리눅스 설치 후 설정 (docker 그룹)](https://docs.docker.com/engine/install/linux-postinstall/)
- Bedrock · Lambda — [Claude Haiku 4.5 모델 카드 (모델 ID · 리전)](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-haiku-4-5.html) · [Bedrock API 키 (단기 · 장기)](https://docs.aws.amazon.com/bedrock/latest/userguide/api-keys.html) · [Bedrock API 키 보안 모범 사례](https://aws.amazon.com/blogs/security/securing-amazon-bedrock-api-keys-best-practices-for-implementation-and-management/) · [boto3 `invoke_model`](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/bedrock-runtime/client/invoke_model.html) · [Lambda 제한 시간](https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html) · [Lambda 실행 역할](https://docs.aws.amazon.com/lambda/latest/dg/lambda-intro-execution-role.html) · [Lambda 함수 URL](https://docs.aws.amazon.com/lambda/latest/dg/urls-configuration.html) · [비동기 호출](https://docs.aws.amazon.com/lambda/latest/dg/invocation-async.html) · [`aws lambda invoke`](https://docs.aws.amazon.com/cli/latest/reference/lambda/invoke.html)
- AWS — [`aws sts get-caller-identity`](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [IAM 모범 사례 (최소 권한)](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [EC2 의 IAM 역할](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [보안 그룹](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-security-groups.html) · [탄력적 IP](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/elastic-ip-addresses-eip.html) · [`aws s3 cp`](https://docs.aws.amazon.com/cli/latest/reference/s3/cp.html)
