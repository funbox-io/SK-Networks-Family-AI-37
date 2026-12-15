---
day: 069
date: 2026-12-15
weekday: 화
week: 16
phase: AI 활용 애플리케이션 개발
title: JavaScript 1일차 — 브라우저와 자바스크립트 · 기본 입출력 · 내부 / 외부 실행 · DOM 트리 · 이름 규칙 · 엄격 모드 · 변수(let · const · var) · 자료형 · 연산자(== vs ===) · 조건문 · 반복문(for · for…of · break · continue)
tags: javascript, js, web, 화면구현, browser, v8, console-log, alert, confirm, document-write, script-tag, dom, document, htmlelement, text-node, textcontent, queryselector, naming-convention, camelcase, pascalcase, use-strict, let, const, var, hoisting, tdz, syntaxerror, typeerror, referenceerror, primitive-types, typeof, symbol, bigint, nan, object, array, template-literal, operators, increment, strict-equality, type-coercion, short-circuit, nullish-coalescing, ternary, if-else, for-loop, for-of, for-in, foreach, while, break, continue, playwright, chromium
---

# Day 069 · 2026-12-15 (화)

`AI 활용 애플리케이션 개발` · 16주차

> **한 줄 요약** — **자바스크립트** 첫날. 수업 파일 12개를 실제 브라우저(Chromium)에서 실행해 콘솔 · 경고창 · 에러를 그대로 받아 보니, `var.html` 은 **스크립트 연결 줄이 없어 콘솔이 비어** 있었고 외부 실행용 `script.js` 는 내부 실행 글('내부 실행 완료!')을 그대로 복사해 두 방식이 구별되지 않았다. `js_dom.html` 의 DOM 트리를 직접 걸어 내려가 `<p>` 가 `HTMLParagraphElement`, `안녕` 이 `Text` 객체임을 확인했고, let 중복 선언은 **SyntaxError 라 파일 전체가 실행되지 않고** const 재할당은 **TypeError 라 앞줄까지는 실행**된다는 차이를 봤다. 조건문 실습은 나이 **18.5 가 어린이 요금**이 되는 빈틈이 있었고, `==` 는 10×10 비교표에서 29칸이 true(`===` 는 9칸)였다.

📂 실습 노트북
- [`lecture/js_basics_dom_variables.ipynb`](./lecture/js_basics_dom_variables.ipynb) — 기본 입출력 · 내부 / 외부 실행 · DOM 트리 · 이름 규칙 · use strict · let / const / var · 자료형 (교재 p.48~73, 수업 `js_inner` · `js_outer` · `js_dom` · `var` · `type`)
- [`lecture/js_operators_if_loops.ipynb`](./lecture/js_operators_if_loops.ipynb) — 산술 · 증감 · 복합 대입 · == vs === · 논리 · 삼항 · if · for · for…of · for…in · while (교재 p.74~85, 수업 `if` · `loop`)

📊 수업 파일 → [`js_inner.html`](./lecture/js_inner.html) · [`js_outer.html`](./lecture/js_outer.html) + [`script.js`](./lecture/script.js) · [`js_dom.html`](./lecture/js_dom.html) · [`var.html`](./lecture/var.html) + [`var-script.js`](./lecture/var-script.js) · [`type.html`](./lecture/type.html) + [`type-script.js`](./lecture/type-script.js) · [`if.html`](./lecture/if.html) + [`if-script.js`](./lecture/if-script.js) · [`loop.html`](./lecture/loop.html) + [`loop-script.js`](./lecture/loop-script.js) (받은 그대로)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (모든 값은 Chromium 에서 실제로 실행한 결과)
📖 교재 → `교재13 · 29. Javascript` (`화면구현교재_v1.pdf`) **p.48~85** (실습 환경 · 브라우저와 JS · DOM · 실행 방법 · 스타일 · 변수 · 자료형 · 연산자 · 조건문 · 반복문) — 다음은 p.86 함수
⚙️ **설치 · 실행** — 수업은 Live Server + F12 Console. 노트북은 `pip install playwright` → `python -m playwright install chromium` → 수업 파일과 같은 폴더에서 실행 (두 노트북 모두 끝까지 실행 · `[ERROR]` 줄은 일부러 낸 JS 에러)

> **출력 표시** — `[log]` 콘솔 · `[alert]` / `[confirm]` 대화상자 · `[ERROR]` 콘솔 에러 · `📝` 고친 부분 · 보충

---

## 1. 브라우저와 자바스크립트 · 실행 방법 (교재 p.49~61)

| 메서드 | 나오는 곳 | 스크립트가 멈추나 |
|---|---|---|
| `console.log()` | 개발자 도구 Console | 아니오 |
| `alert()` | 경고창 | **예** (확인까지) |
| `confirm()` | 확인 / 취소 창 → `true` / `false` | 예 |
| `document.write()` | 웹 화면 (DOM) — 로드 뒤 부르면 문서를 덮어씀 | 아니오 |

```html
<script> console.log("…"); alert("…"); </script>   <!-- 내부 실행 : js_inner.html -->
<script src="script.js"></script>                  <!-- 외부 실행 : js_outer.html -->
```

- 두 파일 모두 `[log] HTML 내부에서 자바스크립트가 실행되었습니다.` → `[alert] 내부 실행 완료!` — 📝 외부 파일 `script.js` 의 글이 내부 실행 파일을 복사한 그대로라 구별이 안 된다 (`외부 실행 완료!` 로 바꿀 것).
- `<script>` 를 `<p>` 보다 **위**에 두면 `getElementById("msg")` 가 `null` — 아직 만들어지지 않은 요소라서. 그래서 `</body>` 바로 앞에 둔다.

## 2. DOM — HTML 이 메모리 속 객체 트리가 된다 (교재 p.54~59 · `js_dom.html`)

![DOM 트리](./lecture/images/anim_01_dom_tree.gif)

🎬 `js_dom.html` 을 열고 브라우저가 만든 노드를 위에서부터 하나씩 그린다. 노드 밑의 글자는 그 객체를 만든 **클래스 이름**(브라우저가 알려 준 `constructor.name`) — `document` 는 `HTMLDocument`, `<p>` 는 `HTMLParagraphElement`, `안녕` 은 `Text`. 마지막에 콘솔 코드 `p.textContent = '반가워'` 를 실행하면 Text 노드의 글자가 바뀌고 화면도 바뀐다.

📝 교재에 없는 것 : 태그 사이의 **줄바꿈 · 들여쓰기도 `#text` 노드**다 (`body` 의 `childNodes` 3개 중 요소는 `<p>` 1개). 요소만 보려면 `children`.

## 3. 이름 규칙 · 엄격 모드 (교재 p.62~63)

| 강제 규칙 (어기면 SyntaxError) | 관례 (어겨도 실행) |
|---|---|
| 숫자로 시작 금지 (`1st` ✖) · 예약어 금지 (`class` ✖) · 기호 금지 (`user-name` ✖) · 대소문자 구별 | 변수 · 함수 camelCase · 클래스 PascalCase · 상수 UPPER_SNAKE_CASE |

📝 교재 p.62 는 관례(camelCase 등)를 '강제 규칙' 과 함께 묶어 설명한다 — 위처럼 구분. p.63 예시 `<script> "use strict"; </html>` → `</script>`. `"use strict"` 를 쓰면 오타 변수 `totl = 100` 이 조용히 새 변수가 되는 대신 **ReferenceError** 가 난다.

## 4. 변수 — let · const · var (교재 p.64~69 · `var.html` + `var-script.js`)

📝 **`var.html` 에는 `<script src="var-script.js"></script>` 가 없다** → Live Server 로 열어도 콘솔이 빈다. 연결 줄을 넣으면 `let 결과 (레벨 변경): 2` · `const 결과 (원주율): 3.14159` 가 나온다.

![let · const 에러](./lecture/images/anim_02_let_const_errors.gif)

🎬 `var-script.js` 를 세 가지로 실행 : 원본은 3줄 출력. 11번째 줄 `let currentLevel = 5;` 의 주석을 풀면 **SyntaxError** — 실행 전 문법 검사에서 걸려 **한 줄도 출력되지 않는다**(코드 전체가 회색). 19번째 줄 `PI = 3.14;` 를 풀면 앞의 3줄이 출력된 **뒤에** TypeError 로 멈춘다.

| | let | const | var (교재 밖) |
|---|---|---|---|
| 재할당 | 가능 | **TypeError** | 가능 |
| 중복 선언 | **SyntaxError** | SyntaxError | 가능 (`5` 로 덮어씀) |
| 초기값 없이 | `undefined` | SyntaxError (Missing initializer) | `undefined` |
| 선언 전 사용 | ReferenceError (**TDZ**) | ReferenceError | `undefined` (호이스팅) |
| 범위 | 블록 `{}` | 블록 | 함수 (if 블록 밖에서도 보임) |

const 배열은 **안쪽**을 바꿀 수 있다 — `fruits.push("banana")` 는 되고 `fruits = []` 에서 TypeError.

## 5. 자료형 (교재 p.70~73 · `type.html` + `type-script.js`)

| 값 | typeof | 비고 |
|---|---|---|
| `100` · `3.14` · `NaN` · `Infinity` | number | NaN · Infinity 도 number |
| `"안녕"` · `true` · `undefined` | string · boolean · undefined | |
| `null` | **object** | 초기 구현의 실수가 남은 것 |
| `9007199254740993n` · `Symbol("id")` | bigint · **symbol** | 📝 교재 p.70 기본형 목록에 Symbol 이 빠짐 → 기본형 7가지 |
| `{name: "홍길동"}` · `[1, 2]` | object · object | 배열은 `Array.isArray()` 로 구별 |

- `0.1 + 0.2 = 0.30000000000000004` · `2**53 + 1 = 9007199254740992` (정수 한계 → BigInt).
- 교재 p.72 '배열은 인덱스를 key 로 가진 Object' — `Object.keys(["A","B","C"])` 는 `["0","1","2"]`(문자열 key), 자기 속성에 `length` 도 있다. `arr[5] = "F"` 를 넣으면 length 6, 3 · 4 번은 빈 칸.

---

## 6. 연산자 (교재 p.74~78)

| 식 | 결과 | 포인트 |
|---|---|---|
| `7 / 2` · `-7 % 3` · `2 ** 10` | 3.5 · **-1** · 1024 | 정수 나눗셈 없음 · 나머지 부호가 파이썬(2)과 다름 |
| `"3" + 1` · `"3" - 1` · `1 + 2 + "3"` | `"31"` · 2 · `"33"` | `+` 는 문자열이 있으면 이어 붙이기 |
| `x = a++` · `y = ++b` (a = b = 10) | 10 · 11 | 뒤에 붙으면 먼저 사용, 앞에 붙으면 먼저 증가 |
| `"사과" && "배"` · `"" \|\| "손님"` · `0 ?? "기본값"` | `"배"` · `"손님"` · 0 | 논리 연산자는 **값**을 돌려줌 |

![== vs ===](./lecture/images/anim_03_equality_table.gif)

🎬 값 10개(`0` `"0"` `""` `false` `null` `undefined` `NaN` `[]` `1` `"1"`)를 서로 비교한 표를 한 줄씩 채운다. `===` 는 대각선만 true(9칸 — `NaN` 은 자기 자신과도 다름), `==` 는 형 변환 때문에 **29칸**이 true 다. `""` 와 `"0"` 은 둘 다 `0` · `false` 와 같다면서 서로는 다르다 — `==` 대신 `===` 를 쓰는 이유.

## 7. 조건문 (교재 p.79~80 · `if.html` + `if-script.js`)

```js
if (age >= 19) { … 성인 1,250원 }
else if (age >= 13 && age <= 18) { … 청소년 720원 }   // 📝 18 과 19 사이가 빠짐
else { … 어린이 450원 }
```

![조건문 경계](./lecture/images/anim_04_if_age_boundary.gif)

🎬 수업 코드의 if 문을 그대로 함수로 감싸 나이 0 ~ 25 (0.5 간격)를 브라우저에서 실행한 결과. 수업 코드는 **18.5 살이 어린이 요금**(빨간 칸)이 되고, 두 번째 조건을 `age >= 13` 으로 고치면 청소년이 된다 — 첫 조건에서 19 이상을 이미 걸렀으므로 `<= 18` 은 필요 없고 오히려 빈틈을 만든다. 음수 나이 · 문자열 `"15"` 도 그대로 통과하므로 실제 서비스라면 입력 검사가 먼저다.

## 8. 반복문 (교재 p.81~85 · `loop.html` + `loop-script.js`)

![for…of · continue · break](./lecture/images/anim_05_loop_trace.gif)

🎬 `loop-script.js` 를 실행하며 지금 몇 번째 회차인지 표시한다. `for (let i=1; i<=5; i++)` 가 손님 번호 1~5 를 부른 뒤, `for…of` 가 주문을 하나씩 꺼낸다 — `"품절"` 은 `continue` 로 그 회차만 건너뛰고, `"마감"` 에서 `break` 로 반복 전체가 끝나 **`"바닐라라떼"` 는 만들지 않는다**. 오른쪽은 실제 콘솔 출력 그대로.

| 문법 | 꺼내는 것 | 파이썬 | 주의 |
|---|---|---|---|
| `for (let i = 0; i < n; i++)` | 인덱스 | `for i in range(n)` | |
| `for (const v of arr)` | 값 | `for v in arr` | 배열 · 문자열 |
| `for (const k in obj)` | key (**문자열**) | `for k in dict` | 배열에 쓰면 `"0"` · `"1"` |
| `while (조건)` | — | `while` | 증가 전에 `continue` → **무한 반복** (guard 20회에서 확인) |

📝 `console.log("[창구 호출] 손님 번호: ", i)` 는 쉼표가 공백을 하나 더 넣어 `손님 번호:  1` (2칸) — 끝 공백을 빼거나 템플릿 리터럴 `` `… ${i}` `` 로. 교재 p.84 의 'continue → 다음 회차 **증감 단계**로' 는 for 문에서만 맞다.

---

## 정리

| 주제 | 기억할 것 |
|---|---|
| 실행 | `<script>` 는 `</body>` 앞 · 외부 파일은 `<script src>` 로 **연결해야** 실행됨 |
| DOM | `document` 에서 출발 · 태그 = 요소 객체 · 글자 = Text 객체 · 줄바꿈도 노드 |
| 변수 | 기본 `const`, 바꿀 때만 `let`, `var` 는 쓰지 않기 · 중복 선언 = SyntaxError(전체 중단) · const 재할당 = TypeError(그 줄에서 중단) |
| 자료형 | 기본형 7가지 (Symbol 포함) · `typeof null === "object"` · 배열은 인덱스 key 객체 |
| 연산자 | 비교는 `===` · `+` 와 문자열 · `&&` `\|\|` 는 값을 돌려줌 |
| 제어 | 범위 조건은 **위에서 걸러진 것**을 이용해 빈틈 없이 · `break` 는 반복 끝 · `continue` 는 이번 회차만 |

## 🔁 복습

**수업 파일 · 교재에서 고친 부분**
- [x] `script.js` (외부 실행) : 글이 내부 실행 파일 복사본 → `외부 파일(script.js)에서…` · `외부 실행 완료!`
- [x] `var.html` : `var-script.js` 연결 줄 없음 → `<script src="var-script.js"></script>` 추가
- [x] `var-script.js` 주석 : 두 에러의 종류 · 시점이 다름 (SyntaxError = 전체 미실행 / TypeError = 그 줄에서 중단)
- [x] `if-script.js` : `age >= 13 && age <= 18` → 18.5 빈틈 → `age >= 13` · 음수 나이 거르기
- [x] `loop-script.js` : `"손님 번호: ", i` → 공백 2칸 · 줄 끝 세미콜론
- [x] 교재 p.50~51 : console 은 `window` 의 기능(Node.js 에도 있음) · document.write 는 DOM 기능 · 로드 뒤 호출 시 문서를 덮어씀
- [x] 교재 p.57~58 : `<p id=“msg">` 둥근 따옴표 · `연결된다..`
- [x] 교재 p.62 : 강제 규칙과 관례 구분 · SNAKE_CASE → UPPER_SNAKE_CASE
- [x] 교재 p.63 : `"use strict"; </html>` → `</script>`
- [x] 교재 p.70 : 기본형에 **Symbol** 추가 (7가지) · `typeof null` 은 `"object"`
- [x] 교재 p.77 : `(불일치))` 괄호
- [x] 교재 p.84 : continue 의 '증감 단계로' 는 for 에서만 — while 은 무한 반복 위험

**직접 해본 것**
- 파이썬(Playwright)으로 Chromium 을 띄워 수업 HTML 12개를 실행하고 console · alert · confirm · 에러를 가로채 출력
- `<script>` 위치 실험 · js_dom.html 의 DOM 트리를 노드 클래스 이름과 함께 출력 · textContent 바꾸기
- var-script.js 복사본의 주석을 하나씩 풀어 SyntaxError / TypeError 비교 · var · TDZ · const 배열
- typeof 12가지 값 · 배열의 key 와 length · 값 10개의 `==` / `===` 표 · 단축 평가 · `??`
- if 문을 나이 10가지(18.5 · -3 · `"15"` 포함)로 돌려 빈틈 찾기 · while + continue 무한 반복을 guard 로 확인

**막혔던 부분 / 질문**
- [ ] DevTools 콘솔에 한 줄씩 입력할 때는 `let` 재선언이 되기도 하는데, 파일로 실행하면 왜 SyntaxError 일까?
- [ ] `document.querySelector` 와 `getElementById` 는 무엇이 다를까? 여러 개를 고르는 `querySelectorAll` 은 배열일까? (for…of 로 돌 수 있나)
- [ ] 다음 시간 함수(교재 p.86~)의 매개변수 기본값 · 스코프는 오늘의 let / var 범위 차이와 어떻게 이어질까?
- [ ] 교재 p.35~47 의 CSS Position · 고급 선택자는 실습 파일을 받지 못해 아직 정리하지 않았다

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- MDN — [JavaScript 가이드](https://developer.mozilla.org/ko/docs/Web/JavaScript/Guide) · [문법과 자료형](https://developer.mozilla.org/ko/docs/Web/JavaScript/Guide/Grammar_and_types) · [표현식과 연산자](https://developer.mozilla.org/ko/docs/Web/JavaScript/Guide/Expressions_and_operators) · [반복문과 반복](https://developer.mozilla.org/ko/docs/Web/JavaScript/Guide/Loops_and_iteration)
- MDN — [`let`](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Statements/let) · [`const`](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Statements/const) · [`var`](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Statements/var) · [엄격 모드](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Strict_mode) · [`typeof`](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Operators/typeof)
- MDN — [동등 비교 및 동일성](https://developer.mozilla.org/ko/docs/Web/JavaScript/Equality_comparisons_and_sameness) · [`for...of`](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Statements/for...of) · [`for...in`](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Statements/for...in) · [`continue`](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Statements/continue)
- MDN — [DOM 소개](https://developer.mozilla.org/ko/docs/Web/API/Document_Object_Model/Introduction) · [`Node.textContent`](https://developer.mozilla.org/ko/docs/Web/API/Node/textContent) · [`Document.write()`](https://developer.mozilla.org/en-US/docs/Web/API/Document/write) · [`<script>`](https://developer.mozilla.org/ko/docs/Web/HTML/Element/script)
- 도구 — [Chrome DevTools Console](https://developer.chrome.com/docs/devtools/console) · [Playwright for Python](https://playwright.dev/python/)
