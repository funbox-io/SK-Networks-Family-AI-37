# 2026-12-15 수업 실습 — JavaScript 1일차 : 실행 방법 · DOM · 변수 · 자료형 · 연산자 · 조건문 · 반복문

| 파일 | 내용 |
|---|---|
| `js_inner.html` | 수업 실습 원본 — 내부 실행 (`<script>` 안에 console.log · alert) (교재 p.60) |
| `js_outer.html` · `script.js` | 수업 실습 원본 — 외부 실행 (`<script src="script.js">`) (교재 p.61) |
| `js_dom.html` | 수업 실습 원본 — `<p id="msg">안녕</p>` · 콘솔에서 DOM 조작 (교재 p.55) |
| `var.html` · `var-script.js` | 수업 실습 원본 — let · const (교재 p.64~69) · 📝 `var.html` 에 스크립트 연결 줄이 없음 |
| `type.html` · `type-script.js` | 수업 실습 원본 — Object · Array (교재 p.70~73) |
| `if.html` · `if-script.js` | 수업 실습 원본 — 나이별 버스 요금 if · else if · else (교재 p.79~80) |
| `loop.html` · `loop-script.js` | 수업 실습 원본 — for · for…of · continue · break (교재 p.81~85) |
| [`js_basics_dom_variables.ipynb`](./js_basics_dom_variables.ipynb) | 교재 p.48~73 — console · alert · confirm · document.write → **내부 / 외부 실행** · script 위치 → **js_dom.html 의 DOM 트리를 걸어 내려가기** · textContent 바꾸기 → 이름 강제 규칙 vs 관례 · use strict → **var.html 연결 누락** · let 중복 선언(SyntaxError) vs const 재할당(TypeError) · var · TDZ · const 배열 → **typeof 7가지 기본형** · 배열 = 인덱스 key 객체 |
| [`js_operators_if_loops.ipynb`](./js_operators_if_loops.ipynb) | 교재 p.74~85 — 산술(문자열 + 숫자) · 증감(앞 / 뒤) · 복합 대입(교재 콘솔 재현) → **== vs ===** · 단축 평가 · `??` · 삼항 → **if-script 나이 10가지 · 18.5 빈틈** → loop-script · 쉼표 공백 · for…in vs for…of · forEach · **while + continue 무한 반복** |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 — 모든 값은 Chromium 에서 수업 파일 · 코드를 실제로 실행한 결과 |

교재 PDF(`화면구현교재_v1.pdf`)는 올리지 않았다. 수업 HTML · JS 파일은 받은 그대로(내용 수정 없음) 올렸고, 고칠 점은 노트북의 📝 에 적었다. 노트북은 수업 파일을 바꾸지 않고, 주석을 풀어 보는 실험도 임시 복사본(`_var_test.js`)으로 한 뒤 지운다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `[log]` | `console.log` 출력 (F12 → Console 에 나오는 것) |
| `[alert]` · `[confirm]` | 경고창 · 확인창의 글자 (노트북에서는 자동으로 '확인') |
| `[ERROR]` | 콘솔의 빨간 에러 (SyntaxError · TypeError · ReferenceError) |
| `📝` | 수업 파일 · 교재에서 고친 부분 · 보충 |

두 노트북 모두 실제로 끝까지 실행 · 오류(파이썬) 0 — `[ERROR]` 줄은 일부러 낸 자바스크립트 에러다.

## 실행 방법
1. 수업 방식 : VS Code **Live Server** 로 HTML 을 열고 F12 → Console (교재 p.49 · `about:blank` 에서 바로 입력도 가능)
2. 노트북 : `pip install playwright` → `python -m playwright install chromium` → 노트북과 같은 폴더에 수업 HTML · JS 12개 → 위에서부터 실행 (각 10초 안팎)
3. 정리 환경 : Python 3.13 · `playwright 1.63` (Chromium 158 · V8)

## 결과 요약
| 실습 | 결과 |
|---|---|
| 내부 / 외부 실행 | 둘 다 `[log] HTML 내부에서 자바스크립트가 실행되었습니다.` + `[alert] 내부 실행 완료!` — 📝 외부 `script.js` 가 내부 파일 글을 그대로 복사 |
| script 위치 | `<p>` 보다 위 → `getElementById` 가 **null** · 아래 → `<p id="msg">안녕</p>` |
| DOM 트리 | `HTMLDocument` → `<!DOCTYPE html>` · `HTMLHtmlElement` → `HTMLHeadElement` · `HTMLBodyElement` → `HTMLParagraphElement` → `Text "안녕"` · 줄바꿈도 `#text` 노드(body 의 childNodes 3 · children 1) |
| textContent | `안녕` → `반가워` (화면도 바뀜) |
| 이름 규칙 | `1st` · `class` · `user-name` → SyntaxError · `$price` · `_id` · `나이` 가능 · `age` ≠ `Age` |
| use strict | 오타 변수 `totl = 100` → 없으면 조용히 생성 · 있으면 ReferenceError |
| var.html | 원본 → **콘솔 출력 없음** · 연결 줄 추가 → 3줄 출력 |
| let 중복 선언 | **SyntaxError** — 앞줄의 console.log 도 하나도 안 나옴 |
| const 재할당 | 3줄 출력 뒤 **TypeError** |
| var · TDZ · const | var 중복 선언 5 · 선언 전 사용 undefined · let 선언 전 사용 ReferenceError · if 블록 밖 var 1 / let undefined · const 배열 push 됨 → 재할당 TypeError |
| 자료형 | typeof : number(NaN · Infinity 도) · string · boolean · undefined · **object(null)** · bigint · symbol · object(배열) · `0.1 + 0.2 = 0.30000000000000004` · `2**53 + 1 = 9007199254740992` |
| 배열 | `Object.keys(arr)` = `["0","1","2"]` · 자기 속성에 `length` · `arr[5]` 넣으면 length 6 · 빈 칸 3 · 4 |
| 산술 | `7 / 2 = 3.5` · `-7 % 3 = -1` · `"3" + 1 = "31"` · `"3" - 1 = 2` · `1 + 2 + "3" = "33"` · `"1" + 2 + 3 = "123"` |
| 증감 · 복합 대입 | `x = a++` → 10 · `y = ++b` → 11 / 교재 p.76 : 10 · 5 · 25 · 5 · 0 |
| 비교 | `3 == "3"` true · `3 === "3"` false · `"" == 0` · `"0" == false` true 인데 `"" == "0"` false · `NaN === NaN` false · `"10" > "9"` false · 10×10 표에서 `==` true 29칸 vs `===` 9칸 |
| 논리 | `"사과" && "배"` → "배" · `"" \|\| "손님"` → "손님" · `0 ?? "기본값"` → 0 · `!!"0"` · `!![]` → true |
| 조건문 | age 15 → 청소년 720원 · **18.5 → 어린이 450원 (빈틈)** · -3 → 어린이 · `"15"` → 청소년 / 고친 조건 18.5 → 청소년 |
| 반복문 | 손님 번호 1~5 · 아메리카노 제조 → 품절 continue → 카페라떼 제조 → 마감 break (바닐라라떼 안 만듦) · `"손님 번호: ", i` → 공백 2칸 |
| for…in · while | 배열 for…in key 는 문자열 `"0"` · while 에서 증가 전 continue → guard 20회에서 강제 종료 |
