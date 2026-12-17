---
day: 070
date: 2026-12-16
weekday: 수
week: 16
phase: AI 활용 애플리케이션 개발
title: JavaScript 2일차 — 함수 선언 · 호출 · return · 매개변수와 인수 · 기본값 · 스코프(전역 · 함수 · 블록) · 함수 표현식 · 화살표 함수 · 콜백 · 이벤트 리스너 · 이벤트 객체 · preventDefault
tags: javascript, js, web, 화면구현, function, return, parameter, argument, default-parameters, prompt, number, scope, global-scope, function-scope, block-scope, shadowing, hoisting, function-expression, anonymous-function, arrow-function, callback, foreach, map, filter, settimeout, event, addeventlistener, event-listener, submit, input, keydown, click, event-object, keyboardevent, inputevent, pointerevent, mouseevent, submitevent, preventdefault, cancelable, defer, bubbling, event-delegation, textcontent, playwright, chromium
---

# Day 070 · 2026-12-16 (수)

`AI 활용 애플리케이션 개발` · 16주차

> **한 줄 요약** — **함수**와 **이벤트**. 수업 파일 15개를 실제 브라우저(Chromium)에서 실행해 보니, `func3` 의 `multiple(10, c=20)` 은 주석의 'b=5(기본값)' 와 달리 **210** 이었다 — 자바스크립트에는 키워드 인수가 없어서 `c=20` 이 전역 변수 `c` 를 만들고 그 값 20 이 **b** 자리로 들어간다(`multiple(10, undefined, 20)` 이 원래 뜻 = 70). `function-expression.html` 은 **스크립트 연결 줄이 없어 콘솔이 비어** 있었고, 콜백에 `greet()` 처럼 괄호를 붙여 넘기면 `TypeError: callback is not a function`. 할 일 목록 `events.html` 은 키보드 · 마우스로 직접 조작해 `[INPUT]` · `[SUBMIT]` · `[warn]` · `[KEYDOWN]` · `[DELETE]` 를 받았고, 복사본에서 `preventDefault()` 를 지우면 `[SUBMIT]` 직후 페이지가 새로고침되어 **목록이 매번 0개**, `defer` 를 지우면 `null.addEventListener` **TypeError** 로 리스너가 하나도 붙지 않았다.

📂 실습 노트북
- [`lecture/js_functions_scope_callback.ipynb`](./lecture/js_functions_scope_callback.ipynb) — 함수 선언 · 호출 · return · 매개변수 · 기본값 · 스코프 · 함수 표현식 · 화살표 함수 · 콜백 (교재 p.86~104, 수업 `func1~3` · `function-expression` · `arrow-function` · `callback`)
- [`lecture/js_events_dom.ipynb`](./lecture/js_events_dom.ipynb) — 이벤트 · 리스너 · 이벤트 객체 · preventDefault · defer · 버블링 (교재 p.105~110, 수업 `events`)

📊 수업 파일 → [`func1.html`](./lecture/func1.html) + [`func1-script.js`](./lecture/func1-script.js) · [`func2.html`](./lecture/func2.html) + [`func2-script.js`](./lecture/func2-script.js) · [`func3.html`](./lecture/func3.html) + [`func3-script.js`](./lecture/func3-script.js) · [`function-expression.html`](./lecture/function-expression.html) + [`function-expression-script.js`](./lecture/function-expression-script.js) · [`arrow-function.html`](./lecture/arrow-function.html) + [`arrow-function-script.js`](./lecture/arrow-function-script.js) · [`callback.html`](./lecture/callback.html) + [`callback-script.js`](./lecture/callback-script.js) · [`events.html`](./lecture/events.html) + [`events-script.js`](./lecture/events-script.js) + [`events-style.css`](./lecture/events-style.css) (받은 그대로) · `boxmodel` · `display` 4개는 [Day 068](../2026-12-14/README.md) 과 같은 파일
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (모든 값 · 화면은 Chromium 에서 실제로 실행한 결과)
📖 교재 → `29. Javascript` (`화면구현교재.pdf`) **p.86~110** (함수 · 매개변수 · 기본값 · 스코프 · 익명 함수 · 화살표 함수 · 콜백 · 이벤트 · 이벤트 객체 · preventDefault · 이벤트 실습) — 다음은 p.111 내장 객체 · p.113 BOM
⚙️ **설치 · 실행** — 수업은 Live Server + F12 Console. 노트북은 `pip install playwright` → `python -m playwright install chromium` → 수업 파일과 같은 폴더에서 실행 (두 노트북 모두 끝까지 실행 · `[ERROR]` 줄은 일부러 낸 JS 에러)

> **출력 표시** — `[log]` 콘솔 · `[warn]` 노란 경고 · `[prompt]` 입력창 · `[ERROR]` 콘솔 에러 · `📝` 고친 부분 · 보충

---

## 1. 함수 선언 · 호출 · return (교재 p.86~88 · `func1`)

```js
function calcSum() { … console.log(`1부터 10까지 더하면 ${sum}입니다.`); }   // 선언
calcSum();                                                                 // 호출
```

- 출력 `1부터 10까지 더하면 55입니다.` — 그런데 `const a = calcSum()` 의 `a` 는 **undefined**. 화면(콘솔)에 찍는 것과 값을 **돌려주는(return)** 것은 다르다. `return sum` 버전은 55 를 돌려주므로 `× 2 = 110` 처럼 이어서 쓸 수 있다.

## 2. 매개변수와 인수 (교재 p.89~91 · `func2`)

| 용어 | 어디에 | `func2` 에서 |
|---|---|---|
| 매개변수 (parameter) | 함수를 **선언**할 때 괄호 안의 이름 | `function calcSum(n)` 의 `n` |
| 인수 (argument) | 함수를 **호출**할 때 넣는 실제 값 | `calcSum(20)` 의 `20` |

![calcSum(20)](./lecture/images/anim_01_calc_sum_loop.gif)

🎬 `func2-script.js` 의 반복문 안에 추적 줄을 넣어 Chromium 에서 실행한 기록. 인수 20 이 매개변수 `n` 으로 들어간 뒤, 20번 도는 동안 `sum += i` 가 1 · 3 · 6 · 10 … 으로 쌓이고(주황 = 이번 회차) 마지막에 공식 `n(n+1)/2 = 210` 과 같은 값이 콘솔에 찍힌다.

📝 실습 목표는 '사용자에게 **입력 받아서**' 인데 코드는 `calcSum(20)` 고정 — `Number(prompt(…))` 로 받으면 된다. `prompt` 는 **문자열**을 돌려주므로 `Number()` 없이 공식에 넣으면 `"100" + 1 = "1001"` → 50050 (정답 5050).

## 3. 매개변수의 기본값 (교재 p.92~94 · `func3`)

![기본값](./lecture/images/anim_02_default_params.gif)

🎬 `multiple(a, b=5, c=10)` 에 실제로 어떤 값이 들어갔는지 함수 안에서 찍어 본 기록. 파랑 = 넘긴 인수, 초록 = 기본값, 노랑 = `null`. 수업 2번째 호출 `multiple(10, c=20)` 은 20 이 **b** 로 들어가 `10×20+10 = 210` 이 되고 오른쪽 위에 **전역 변수 c = 20** 이 생긴다. 'c 만 20' 을 원하면 `multiple(10, undefined, 20)` = 70 — `undefined` 를 넘긴 자리만 기본값이 쓰이고, `null` 은 기본값을 쓰지 않아 `10×null+20 = 20`.

📝 **고친 부분** — 주석 'a=10, b=5(default)' 는 틀림 (출력 70 · **210** · 60). 자바스크립트에는 파이썬 같은 키워드 인수가 없다. 엄격 모드(`"use strict"`)에서는 `c=20` 이 ReferenceError.

## 4. 스코프 (교재 p.95~97)

![스코프](./lecture/images/anim_03_scope_lookup.gif)

🎬 같은 코드 안의 세 위치(★)에서 `typeof` 로 다섯 변수가 보이는지 확인한 결과. 블록 안에서는 다섯 개 모두 보이고, 블록 밖에서는 `blockMsg` 만 사라지고, 함수 밖에서는 `globalMsg` 하나만 남는다 — **안쪽에서 바깥은 보이고, 바깥에서 안쪽은 안 보인다**. 블록 안에서 선언한 `var varMsg` 는 블록을 무시하고 함수 끝까지 보인다.

📝 교재는 전역 · 블록 스코프만 소개 → **함수 스코프**(매개변수 · 함수 안 변수 · var) 보충. 안쪽에서 같은 이름을 다시 `let` 하면 바깥 변수를 **가린다**(안 99 / 밖 1). 교재 p.97 실습 화면은 비어 있어 위 코드로 확인했다.

## 5. 함수 표현식 · 화살표 함수 (교재 p.98~102)

```js
const sum = function (a, b) { return a + b; };   // 함수 표현식 (익명 함수를 변수에)
const sum = (a, b) => a + b;                      // 화살표 함수 (식 하나 → {} · return 생략)
```

- 📝 **`function-expression.html` 에는 `<script src="function-expression-script.js">` 가 없다** → 콘솔이 빈다. 넣으면 `30` · `320` (`arrow-function.html` 도 같은 값).
- 선언문은 정의보다 **먼저** 불러도 된다(5) · 표현식은 `ReferenceError: Cannot access 'expressed' before initialization`.
- 화살표 함수 여러 모양 → `30 30 undefined 49 안녕 {"name":"홍길동"}` — `{ a + b; }` 처럼 중괄호를 쓰고 return 을 빼면 **undefined**, 객체를 돌려줄 때는 `({ … })`.

📝 교재 p.101 '중괄호와 return 생략' 은 **식 하나일 때만** · `=> '결과값'` 의 따옴표는 문자열처럼 보임 · 화살표 함수는 자기 `this` 가 없다. p.99 `output = sum(10,20)` 은 선언 없이 대입 → 전역 변수 (`const output`). p.98 '익명 함수 종류에 콜백' → 콜백은 **쓰임새**라 이름 있는 함수도 콜백이 된다. 수업 스크립트의 `// 재할당 실행` 은 재할당이 아니라 **한 번 더 호출**.

## 6. 콜백 (교재 p.103~104 · `callback`)

| 넘긴 것 | 결과 |
|---|---|
| `processUserInput(greet)` (수업) | `안녕하세요, 홍길동님!` — 함수 자체를 넘겨 **나중에** 불림 |
| `processUserInput(greet())` | `안녕하세요, undefined님!` → **TypeError: callback is not a function** (지금 실행된 결과 undefined 가 넘어감) |
| 화살표 · 익명 함수를 바로 | `반갑습니다, 홍길동님!` · `이름 길이 : 3글자` |
| `forEach` · `map` · `filter` · `setTimeout` | `[2700,4050,4500]` · `[4500,5000]` · setTimeout 콜백은 다음 줄보다 **나중에** |

📝 `callback.html` 제목 `함수 함수: 콜백 함수` → `함수 실습: 콜백 함수`.

---

## 7. 이벤트 · 리스너 — 할 일 목록 (교재 p.105~110 · `events`)

```js
form.addEventListener("submit", (event) => { event.preventDefault(); … li.append(span, deleteBtn); … });
input.addEventListener("input",   (event) => console.log(`[INPUT] 현재 입력값: ${event.target.value}`));
input.addEventListener("keydown", (event) => { if (event.key === "Escape") input.value = ""; });
```

![할 일 목록](./lecture/images/anim_04_events_todo.gif)

🎬 `events.html` 을 Playwright 가 실제로 타이핑 · 클릭하며 찍은 화면과 콘솔(굵게 = 그 단계에서 새로 찍힌 줄). 글자마다 `[INPUT]`, Enter 와 [추가] 클릭은 둘 다 form 의 **submit** 하나로 `[SUBMIT]`, 빈 값은 노란 `[경고]`, ESC 는 입력창만 비우고(코드로 바꾼 값은 input 이벤트를 만들지 않아 `[INPUT]` 없음), [삭제] 는 그 `li` 만 지운다.

- 교재 p.106 예시(버튼 클릭 → 제목 글자 · 색 변경)도 실행 — `['버튼이 클릭되었습니다!', 'blue']`.
- 새 항목을 `textContent` 로 넣으므로 `<b>굵게?</b>` 를 입력해도 태그가 아니라 **글자**로 들어간다 (`innerHTML` 이었다면 실행됨).
- span 80% · 버튼 18% 가 간격 0 으로 붙는다 — JS 로 붙인 요소라 사이에 공백 `#text` 가 없다 (Day 068 inline-block 간격과 반대).

## 8. 이벤트 객체 (교재 p.107~108)

| 교재 p.108 | Chromium 이 실제로 넘긴 객체 | 꺼낸 값 |
|---|---|---|
| KeyboardEvent | `KeyboardEvent` | `key "A"` · `code "KeyA"` |
| InputEvent | `InputEvent` | `data "A"` · `inputType "insertText"` · (대상의 `value`) |
| MouseEvent (click) | **`PointerEvent`** | `clientX` · `button 0` · `instanceof MouseEvent` → true |
| SubmitEvent | `SubmitEvent` | `submitter` = `add-btn` |

📝 최신 Chrome 의 click 은 MouseEvent 를 상속한 **PointerEvent** (속성은 그대로 쓸 수 있음). 교재 InputEvent 칸의 `e.target.value` 는 이벤트가 아니라 **입력창**의 값이고, InputEvent 자체 속성은 `data` · `inputType`.

## 9. `preventDefault()` · `defer` — 지우면? (교재 p.109)

![preventDefault 비교](./lecture/images/anim_05_prevent_default.gif)

🎬 왼쪽은 수업 코드, 오른쪽은 `event.preventDefault();` 한 줄만 지운 복사본. 둘 다 리스너는 실행되어 `[SUBMIT]` 이 찍히지만, 오른쪽은 그 **직후** 브라우저 기본 동작(폼 제출)으로 문서가 다시 로드되어(로드 횟수 1 → 2 → 3, 주소 끝 `?`) 목록이 매번 사라진다. 왼쪽은 같은 문서에 항목이 쌓인다.

| 실험 | 목록 | 콘솔 |
|---|---|---|
| 수업 파일 그대로 | `['우유']` | `[SUBMIT] 새로운 항목 추가: "우유"` |
| `preventDefault()` 삭제 | `[]` · 주소 `…?` | `[SUBMIT]` 뒤 새로고침 (F12 콘솔은 Preserve log 를 켜야 보임) |
| `defer` 삭제 | `[]` | `TypeError: Cannot read properties of null (reading 'addEventListener')` — `<head>` 에서 `<form>` 보다 먼저 실행 |

📝 `preventDefault()` 는 **기본 동작**만 막고, 부모로 전달되는 **버블링**은 막지 않는다 (`stopPropagation()`) — 삭제 버튼 클릭은 li → ul → .card → body 리스너로 차례로 전달됐다(`e.target` 은 계속 버튼, `e.currentTarget` 은 리스너가 붙은 요소). 그래서 `ul` 하나에 리스너를 두는 **이벤트 위임**도 된다. 또 '모든 이벤트에서 호출 가능' 이지만 효과는 `e.cancelable` 이 true 일 때만 — `input` 은 false.

---

## 정리

| 주제 | 기억할 것 |
|---|---|
| 함수 | 출력(`console.log`)과 반환(`return`)은 다르다 · return 이 없으면 undefined |
| 매개변수 | 선언의 이름 = 매개변수 · 호출의 값 = 인수 · `prompt` 값은 문자열 → `Number()` |
| 기본값 | **`undefined` 자리만** 기본값 · 키워드 인수 없음 (`f(10, c=20)` ✖) |
| 스코프 | 전역 ⊃ 함수 ⊃ 블록 · 안 → 밖은 보이고 밖 → 안은 안 보임 · var 는 함수 스코프 |
| 함수 = 값 | 표현식 · 화살표 함수로 변수에 담음 · 선언문만 정의 전 호출 가능 · 화살표 `{}` 엔 return |
| 콜백 | 함수를 **괄호 없이** 넘김 → 나중에 불림 · `greet()` 를 넘기면 결과값이 넘어감 |
| 이벤트 | `요소.addEventListener("종류", 콜백)` · 첫 매개변수 = 이벤트 객체 · submit 은 form 에 · `defer` 또는 `</body>` 앞 |
| preventDefault | 기본 동작(새로고침 · 링크 이동)만 취소 · 버블링은 `stopPropagation` |

## 🔁 복습

**수업 파일 · 교재에서 고친 부분**
- [x] `func3-script.js` : `multiple(10,c=20)` · 주석 'b=5(default)' → 실제 **210** (20 이 b 로 · 전역 c 생성) → `multiple(10, undefined, 20)` = 70
- [x] `func2-script.js` : '입력 받아서' 인데 20 고정 → `Number(prompt(…))` (prompt 는 문자열)
- [x] `function-expression.html` : 스크립트 연결 줄 없음 → `<script src="function-expression-script.js"></script>` 추가
- [x] `function-expression-script.js` · `arrow-function-script.js` : `// 재할당 실행` → 한 번 더 호출
- [x] `callback.html` : 제목 `함수 함수: 콜백 함수` → `함수 실습: 콜백 함수`
- [x] 교재 p.95 : 전역 · 블록에 **함수 스코프** · 가림(shadowing) 보충
- [x] 교재 p.98 : 콜백은 익명 함수의 '종류' 가 아니라 쓰임새
- [x] 교재 p.99 : `output = sum(10,20)` → `const output` (선언 없는 대입 = 전역 변수)
- [x] 교재 p.101 : `{}` · return 생략은 식 하나일 때만 · `'결과값'` 따옴표 · 객체는 `({})` · 자기 this 없음
- [x] 교재 p.108 : click 은 PointerEvent (MouseEvent 상속) · InputEvent 의 `e.target.value` 는 대상 요소의 값 (`e.data` · `e.inputType`)
- [x] 교재 p.109 : preventDefault 는 버블링을 막지 않음 · 효과는 `cancelable` 일 때만

**직접 해본 것**
- 파이썬(Playwright)으로 Chromium 을 띄워 수업 HTML 7개를 실행하고 console · prompt · 에러를 가로채 출력
- 출력 vs return · prompt 입력 문자열 · 기본값에 `undefined` / `null` / 아무것도 안 넘기기 · 엄격 모드 `c=20`
- `typeof` 로 세 위치의 스코프 확인 · 가림 · 선언문 vs 표현식 호이스팅 · 화살표 함수 6가지 모양
- 콜백에 `greet()` 를 넘겨 에러 내기 · forEach · map · filter · setTimeout 순서
- events.html 을 키보드 · 마우스로 조작 · 이벤트 객체 클래스 · `<b>` 입력 · preventDefault / defer 를 지운 복사본 · 버블링 경로 · 배치 측정

**막혔던 부분 / 질문**
- [ ] 화살표 함수에 '자기 this 가 없다' 는 것이 이벤트 리스너 안에서는 어떤 차이를 만들까? (`function` 리스너의 `this` 는 `e.currentTarget`)
- [ ] `setTimeout(콜백, 0)` 이어도 다음 줄보다 늦게 실행될까? (이벤트 루프)
- [ ] 이벤트 위임으로 바꾸면 수업 코드의 `li.remove()` 와 `console.log(value)` 는 어떻게 쓸까? (`closest("li")`)
- [ ] 다음 교재 p.111~ 내장 객체(Math · JSON) · p.113~ BOM(window · location · history) 은 실습 파일을 받으면 정리
- [ ] 교재 p.35~47 의 CSS Position · 고급 선택자는 실습 파일을 받지 못해 아직 정리하지 않았다

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- MDN — [함수 (가이드)](https://developer.mozilla.org/ko/docs/Web/JavaScript/Guide/Functions) · [기본값 매개변수](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Functions/Default_parameters) · [화살표 함수](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Functions/Arrow_functions) · [`function` 표현식](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Operators/function) · [스코프 (용어)](https://developer.mozilla.org/en-US/docs/Glossary/Scope) · [콜백 함수 (용어)](https://developer.mozilla.org/ko/docs/Glossary/Callback_function)
- MDN — [`Array.prototype.map()`](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Global_Objects/Array/map) · [`Array.prototype.filter()`](https://developer.mozilla.org/ko/docs/Web/JavaScript/Reference/Global_Objects/Array/filter) · [`setTimeout()`](https://developer.mozilla.org/en-US/docs/Web/API/Window/setTimeout) · [`prompt()`](https://developer.mozilla.org/en-US/docs/Web/API/Window/prompt)
- MDN — [이벤트 소개](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Events) · [`addEventListener()`](https://developer.mozilla.org/ko/docs/Web/API/EventTarget/addEventListener) · [`Event.preventDefault()`](https://developer.mozilla.org/ko/docs/Web/API/Event/preventDefault) · [`Event.cancelable`](https://developer.mozilla.org/en-US/docs/Web/API/Event/cancelable) · [`Event.currentTarget`](https://developer.mozilla.org/en-US/docs/Web/API/Event/currentTarget)
- MDN — [`PointerEvent`](https://developer.mozilla.org/en-US/docs/Web/API/PointerEvent) · [`InputEvent`](https://developer.mozilla.org/en-US/docs/Web/API/InputEvent) · [`KeyboardEvent.key`](https://developer.mozilla.org/en-US/docs/Web/API/KeyboardEvent/key) · [`SubmitEvent.submitter`](https://developer.mozilla.org/en-US/docs/Web/API/SubmitEvent/submitter) · [`<script defer>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/script#defer)
- 도구 — [Chrome DevTools Console](https://developer.chrome.com/docs/devtools/console) · [Playwright for Python](https://playwright.dev/python/)
