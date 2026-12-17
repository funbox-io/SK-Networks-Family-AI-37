# 2026-12-16 수업 실습 — JavaScript 2일차 : 함수 · 매개변수 · 기본값 · 스코프 · 함수 표현식 · 화살표 함수 · 콜백 · 이벤트

| 파일 | 내용 |
|---|---|
| `func1.html` · `func1-script.js` | 수업 실습 원본 — 함수 선언 · 호출 (1부터 10까지 합) (교재 p.86~88) |
| `func2.html` · `func2-script.js` | 수업 실습 원본 — 매개변수 `n` · 인수 `20` (교재 p.89~91) |
| `func3.html` · `func3-script.js` | 수업 실습 원본 — 매개변수 기본값 `multiple(a, b=5, c=10)` (교재 p.92~94) · 📝 `multiple(10,c=20)` 은 210 |
| `function-expression.html` · `function-expression-script.js` | 수업 실습 원본 — 익명 함수 · 함수 표현식 (교재 p.98~100) · 📝 HTML 에 스크립트 연결 줄이 없음 |
| `arrow-function.html` · `arrow-function-script.js` | 수업 실습 원본 — 화살표 함수 (교재 p.101~102) |
| `callback.html` · `callback-script.js` | 수업 실습 원본 — 콜백 함수 `processUserInput(greet)` (교재 p.103~104) |
| `events.html` · `events-script.js` · `events-style.css` | 수업 실습 원본 — 할 일 목록 : submit · input · keydown · click 리스너 · `preventDefault()` (교재 p.105~110) |
| `boxmodel.html` · `box-style.css` · `display.html` · `display-style.css` | 수업 실습 원본 — **Day 068 과 같은 파일**(내용 동일) · 정리는 [Day 068 `css_box_model_display.ipynb`](../../2026-12-14/lecture/css_box_model_display.ipynb) |
| [`js_functions_scope_callback.ipynb`](./js_functions_scope_callback.ipynb) | 교재 p.86~104 — 함수 선언 · 호출 · **출력 vs return** → 매개변수 · 인수 · `prompt` 입력은 문자열 → **기본값 (`c=20` 은 키워드 인수가 아님)** · `undefined` / `null` → **전역 · 함수 · 블록 스코프** · 가림 → 함수 표현식 · **연결 누락** · 호이스팅 차이 → 화살표 함수 여러 모양 → 콜백 · `greet()` 를 넘기면 TypeError · forEach · map · filter · setTimeout |
| [`js_events_dom.ipynb`](./js_events_dom.ipynb) | 교재 p.105~110 — 이벤트 · 리스너 · 교재 p.106 예시 클릭 → **events.html 을 키보드 · 마우스로 조작** (입력 · Enter · 추가 · 빈 값 · ESC · 삭제) · textContent 안전성 → **실제 이벤트 객체 클래스** (click = PointerEvent) · cancelable → **preventDefault · defer 를 지운 복사본** → 버블링 · 이벤트 위임 · inline-block 배치 |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 — 모든 값 · 화면은 Chromium 에서 수업 파일 · 코드를 실제로 실행한 결과 |

교재 PDF(`화면구현교재.pdf`)는 올리지 않았다. 수업 HTML · JS · CSS 파일은 받은 그대로(내용 수정 없음) 올렸고, 고칠 점은 노트북의 📝 에 적었다. 노트북은 수업 파일을 바꾸지 않고, 한 줄을 지워 보는 실험도 임시 복사본(`_ev_B.html` 등)으로 한 뒤 지운다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `[log]` | `console.log` 출력 (F12 → Console 에 나오는 것) |
| `[warn]` | `console.warn` — 콘솔의 노란 경고 |
| `[prompt]` | 입력창의 질문 ← 노트북이 대신 넣은 값 |
| `[ERROR]` | 콘솔의 빨간 에러 (ReferenceError · TypeError) |
| `📝` | 수업 파일 · 교재에서 고친 부분 · 보충 |

두 노트북 모두 실제로 끝까지 실행 · 오류(파이썬) 0 — `[ERROR]` 줄은 일부러 낸 자바스크립트 에러다.

## 실행 방법
1. 수업 방식 : VS Code **Live Server** 로 HTML 을 열고 F12 → Console
2. 노트북 : `pip install playwright` → `python -m playwright install chromium` → 노트북과 같은 폴더에 수업 HTML · JS · CSS → 위에서부터 실행 (각 10~15초) — 사람의 입력 · 클릭은 Playwright 가 대신 한다
3. 정리 환경 : Python 3.13 · `playwright 1.63` (Chromium 158)

## 결과 요약
| 실습 | 결과 |
|---|---|
| func1 | `1부터 10까지 더하면 55입니다.` · 출력만 하는 `calcSum()` 의 값은 **undefined** · return 버전은 55 (두 배 110) |
| func2 | `1부터 20까지 더하면 210입니다.` · prompt `"100"` → `Number()` 로 5050 · 문자열 그대로 공식에 넣으면 50050 (`"100" + 1 = "1001"`) |
| func3 | `70` · **`210`** · `60` — 2번째 `multiple(10,c=20)` 은 주석(b=5)과 달리 20 이 **b** 로 → 210 + 전역 변수 `c = 20` 생김 · 엄격 모드면 ReferenceError |
| 기본값 조건 | `multiple(10, undefined, 20)` = 70 (b 만 기본값) · `null` 은 기본값 X → 20 · `multiple()` → NaN |
| 스코프 | 블록 안 `전역 함수 블록 매개변수` · 블록 밖 `전역 함수 undefined var` · 함수 밖 `전역 undefined undefined undefined` · 가림 99 / 1 |
| function-expression | 원본 → **콘솔 출력 없음** · 연결 줄 추가 → 30 · 320 · 선언문은 정의 전 호출 가능(5) · 표현식은 ReferenceError |
| arrow-function | 30 · 320 · 여러 모양 `30 30 undefined 49 안녕 {"name":"홍길동"}` (중괄호에 return 이 없으면 undefined) |
| callback | `안녕하세요, 홍길동님!` · `processUserInput(greet())` → `undefined님!` + **TypeError: callback is not a function** · map `[2700,4050,4500]` · filter `[4500,5000]` |
| events.html | 글자마다 `[INPUT]` · Enter / [추가] → `[SUBMIT]` · 빈 값 → `[warn]` · ESC → `[KEYDOWN]` (값 비움 · `[INPUT]` 없음) · 삭제 → `[DELETE]` · `<b>` 입력은 글자 그대로 |
| 이벤트 객체 | keydown `KeyboardEvent` · input `InputEvent` (cancelable false) · click **`PointerEvent`** (MouseEvent 상속) · submit `SubmitEvent` (submitter `add-btn`) |
| preventDefault · defer | 원본 → 목록 유지 · preventDefault 삭제 → `[SUBMIT]` 직후 새로고침 · 목록 0 · 주소 끝 `?` · defer 삭제 → **TypeError (null.addEventListener)** |
| 버블링 · 배치 | 삭제 클릭이 li → ul → .card → body 순서로 전달 · span 387.2px(80%) + 버튼 87.1px(18%) · 사이 간격 0 |
