---
day: 068
date: 2026-12-14
weekday: 월
week: 16
phase: AI 활용 애플리케이션 개발
title: CSS 1일차 — HTML 과 CSS · 스타일 적용 3가지(인라인 · 내부 · 외부) · 선택자(전체 · 태그 · 클래스 · 아이디) · 우선순위와 캐스케이딩(!important · 명시도 · 소스 순서) · 텍스트 · 글꼴 · 박스 모델 · box-sizing · 테두리 · 여백 · display
tags: html, css, web, 화면구현, live-server, inline-style, internal-style-sheet, external-style-sheet, link, selector, universal-selector, type-selector, class-selector, id-selector, specificity, cascading, important, source-order, hex-color, rgb, text-align, line-height, font-family, font-size, font-weight, box-model, margin, border, padding, content, box-sizing, content-box, border-box, border-radius, shorthand, margin-auto, display, block, inline, inline-block, margin-collapsing, replaced-element, getcomputedstyle, getboundingclientrect, devtools, playwright, chromium
---

# Day 068 · 2026-12-14 (월)

`AI 활용 애플리케이션 개발` · 16주차

> **한 줄 요약** — 화면 구현 과목 첫날, **CSS** 를 배웠다. 수업 파일 3쌍을 실제 브라우저(Chromium)로 열어 계산값을 재 보니 `start.html` 마지막 문장은 '빨간색으로 출력됩니다' 라고 쓰여 있지만 **인라인 style 이 id 를 이겨 aqua** 로 나왔고, 규칙을 하나씩 더하면 태그 → class → id → 인라인 → `!important` 순서로 이기는 쪽이 바뀌었다. 박스 모델은 Content 240 → Padding 280 → **Border 292** → Margin 340 으로 정확히 계산대로였고, box-sizing 은 300px vs 240px. display 실측에서는 교재에 없는 두 규칙 — 위아래 block 의 **마진 겹침(12 + 12 → 12px)** 과 inline-block 사이의 **공백 약 4px** — 도 확인했다.

📂 실습 노트북
- [`lecture/css_selectors_cascade.ipynb`](./lecture/css_selectors_cascade.ipynb) — 스타일 형식 · 적용 3가지 · 선택자 · 명시도 · 캐스케이딩 · 헥스 색 · line-height · font-family (교재 p.2~22, 수업 `start.html` · `style.css`)
- [`lecture/css_box_model_display.ipynb`](./lecture/css_box_model_display.ipynb) — 박스 모델 · box-sizing · border · 단축 표기 · 가운데 정렬 · display (교재 p.23~34, 수업 `boxmodel.html` · `display.html`)

📊 수업 파일 → [`start.html`](./lecture/start.html) + [`style.css`](./lecture/style.css) · [`boxmodel.html`](./lecture/boxmodel.html) + [`box-style.css`](./lecture/box-style.css) · [`display.html`](./lecture/display.html) + [`display-style.css`](./lecture/display-style.css) (받은 그대로)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (프레임마다 Chromium 으로 실제 렌더링한 화면 + 잰 값)
📖 교재 → `교재13 · 28. CSS` **p.1~34** (실습 환경 · HTML 과 CSS · 스타일 형식 · 스타일 종류 · 선택자 · 캐스케이딩 · 텍스트 · 글꼴 · 박스 모델 · 테두리 · 여백 · display) — 다음은 p.35 Position 속성
⚙️ **설치 · 실행** — 수업은 VS Code **Live Server** + F12 개발자 도구. 노트북은 `pip install playwright matplotlib` → `python -m playwright install chromium` → HTML · CSS 와 같은 폴더에서 실행 (두 노트북 모두 끝까지 실행 · 오류 0)

> **출력 표시** — 표시 없음 = 실제 실행 (브라우저 계산값 · 화면 캡처) · `📝` 고친 부분 · 보충

---

## 1. 스타일을 적용하는 3가지 방법 (교재 p.4~9 · `start.html`)

```html
<p style="color: red; font-size: 20px;">…</p>              <!-- 인라인 : 태그 안 style 속성 -->
<style> p.blue {color: blue;} </style>                     <!-- 내부 : <head> 안 <style> -->
<link rel="stylesheet" href="style.css">                   <!-- 외부 : 별도 .css 파일 -->
```

| `start.html` 문장 | 걸린 규칙 | 실제 색 |
|---|---|---|
| 이 글자만 빨강고 크게 보입니다. | 인라인 | red · 20px |
| 이 문장은 파랗게 보입니다. | 내부 `p.blue` (0,1,1) vs 외부 `p` (0,0,1) | blue |
| 이 문장은 어떤 색으로 어떻게 보이나요? | 외부 `p.green` · `p` | **green** |
| 이 글자는 / 이 본문도 빨개집니다. | `.red-text` — div · p 둘 다 | red |
| 웹사이트의 메인 상단 바입니다. | `#main-header` | 배경 yellow |
| 이 텍스트는 빨간색(red)으로 출력됩니다. | `#main-title` red vs `.sub-title` blue vs `p` green vs **인라인 aqua** | **aqua** |

📝 마지막 문장의 설명과 결과가 다르다 — 교재 p.15 예시에는 인라인 style 이 없지만, 수업 파일에는 `style="color:aqua"` 가 붙어 있어 인라인이 이긴다. `빨강고` → 빨갛고 (오타).

---

## 2. 선택자와 우선순위 — 규칙이 부딪치면 (교재 p.10~18)

| 선택자 | 문법 | 명시도 (id, class, 태그) |
|---|---|---|
| 전체 | `*` | (0, 0, 0) |
| 태그 | `p` | (0, 0, 1) |
| 클래스 | `.red-text` | (0, 1, 0) |
| 태그 + 클래스 | `p.green` | (0, 1, 1) |
| 아이디 | `#main-title` | (1, 0, 0) |
| 인라인 | `style="…"` | 모든 선택자보다 위 |

![우선순위 애니메이션](./lecture/images/anim_01_cascade_specificity.gif)

🎬 같은 문장(`id="main-title" class="sub-title"`)에 규칙을 하나씩 더할 때마다 Chromium 으로 다시 그린 화면. `p` green → `.sub-title` blue → `#main-title` red → 인라인 aqua → `.sub-title { … !important }` orange 로 이긴 규칙만 진하게 남고 진 규칙에는 취소선이 그어진다 (DevTools Styles 탭과 같은 모양).

**캐스케이딩 3원칙을 브라우저가 따지는 순서** : ① `!important` → ② 명시도 (왼쪽 자리부터 비교 — `div p span` (0,0,3) 도 `.x` (0,1,0) 에 진다) → ③ 소스 순서 (나중 것)

| 실험 | 결과 |
|---|---|
| `p {color: blue;} p {color: green;}` (교재 p.16) | green — 같은 명시도면 나중 것 |
| `<style>` 다음 `<link>` / `<link>` 다음 `<style>` (같은 명시도) | 외부 / 내부 — **'내부가 외부보다 강하다' 는 규칙은 없다**, 순서만 따진다 |
| `.notice {red !important}` vs `#n {blue}` | red |
| `!important` 끼리 : `.x` vs `#n` | blue — 다시 명시도 |
| `.x {red !important}` vs 인라인 aqua / 인라인 aqua `!important` | red / aqua |

📝 교재 p.12~13 의 `(. red-text)` · `(# main-header)` 처럼 **기호 뒤를 띄우면 잘못된 선택자**가 되어 브라우저가 규칙 전체를 버린다 (2개 중 1개만 남음 확인). p.8 주석 '`p.blue` → 이 문서의 모든 p 태그는 파란색' 은 **class="blue" 인 p 만**.

---

## 3. 텍스트 · 글꼴 (교재 p.19~22)

| 항목 | 확인한 값 |
|---|---|
| 헥스 `#2563EB` | 25 · 63 · EB → RGB (37, 99, 235) · `#f00` → rgb(255, 0, 0) |
| `line-height: 1.5` (16px) | 줄 24px · 3줄 문단 72px / `2` → 32px · 96px |
| `font-weight: bold` | 계산값 700 (`normal` = 400 · 100~900 숫자 가능) |

📝 교재 p.21 의 `font-family: ‘Noto Sans KR’, 'Malgun Gothic’, sans-serif;` 에는 PPT 가 바꾼 **둥근 따옴표**가 섞여 있다. 곧은 `'` 로 열고 둥근 `’` 로 끝난 문자열이 닫히지 않아 **font-family 가 무효**가 되고, 교재처럼 여러 줄이면 **다음 줄 `font-size: 28px` 까지**(16px 로 남음), 한 줄에 쓰면 **뒤의 규칙까지** 사라졌다. 📝 p.19 '0~9 와 A~F 로 1부터 16' → **0부터 15** (한 자리 16가지 · 두 자리 0~255).

---

## 4. 박스 모델 · box-sizing (교재 p.23~28 · `boxmodel.html`)

```css
.box-model { width: 240px; height: 60px; padding: 20px; border: 6px solid #2563eb; margin: 24px; }
```

![박스 모델 4겹](./lecture/images/anim_02_box_model_layers.gif)

🎬 `boxmodel.html` 의 실제 화면 위에, 브라우저가 잰 값으로 안쪽부터 Content(240×60) → Padding(280×100) → Border(292×112) → Margin(340×160) 상자를 하나씩 겹쳐 그린다. 화면에 보이는 파란 상자는 Border 까지(292×112 = `getBoundingClientRect`)이고, Margin 은 칠해지지 않는 바깥 자리다.

| `width: 240px` | content-box (기본값) | border-box (실무 표준) |
|---|---|---|
| 240 이 가리키는 곳 | Content | Border 바깥선까지 |
| 실제 상자 (padding 20 · border 10) | **300**×84 | **240**×102 |
| Content | 240 | 180 — 글자가 두 줄로 접혀 높이가 늘어남 |
| `width: 50%` 2개를 폭 400 부모에 | 224 + 224 = 448 → 아래 줄로 넘침 | 200 + 200 = 400 → 한 줄 |

![box-sizing](./lecture/images/anim_03_box_sizing_padding.gif)

🎬 padding 을 0 → 40px 로 늘리며 두 상자를 다시 그린다. content-box 상자는 260 → 340px 로 커지고, border-box 는 240px 그대로인 대신 안쪽 Content 가 220 → 140px 로 줄어든다.

| 테두리 · 여백 | 확인 |
|---|---|
| `margin: 10px 20px 30px` | 위 10 · 오른쪽 20 · 아래 30 · 왼쪽 20 (빠진 왼쪽 = 오른쪽 복사) |
| `margin: 0 auto` | width 300 → 좌우 150 · 150 **가운데** / width auto · inline span → 가운데 안 됨 |
| `border-radius: 50%` | 정사각형 → **원** · 직사각형 → **타원** (📝 교재 '동심원' 은 잘못) |

---

## 5. display — block · inline · inline-block (교재 p.29~34 · `display.html`)

| `display.html` 실측 | 크기 | 배치 |
|---|---|---|
| block (div · span 모두) | 220×50 | 같은 x · 한 줄씩 |
| inline (width 220 · height 100 지정) | **111×33** (글자 크기 · 지정값 무시) | 같은 y 에 나란히 |
| inline-block | 180×50 | 나란히 |

![inline vs inline-block margin-top](./lecture/images/anim_04_display_margin_top.gif)

🎬 세 요소에 같은 `margin-top` 을 0 → 50px 로 늘린다. block 과 inline-block 은 그만큼 내려가지만(26 → 76 · 5 → 55px), **inline 은 그대로**(−1px) — 위아래 margin 을 무시한다. padding 20px 을 준 inline 은 배경이 윗줄 · 아랫줄 글자 위로 삐져나와 겹쳐도 줄 높이 24px 은 그대로였다.

![부모 폭에 따른 배치](./lecture/images/anim_05_display_wrap.gif)

🎬 부모 폭을 640 → 200px 로 줄인다. block 은 늘 자기 줄, **inline** 은 글자 단위로 쪼개져 다음 줄로 이어지고(조각 2 → 3), **inline-block** 은 상자 통째로 내려간다(한 줄 → 2줄 → 3줄) — 메뉴 · 버튼을 inline-block 으로 만드는 이유.

📝 교재에 없는 두 가지 : ① 위아래로 붙은 block 의 세로 margin 은 더해지지 않고 큰 쪽만 남는다 — **마진 겹침** (12 + 12 → 12px). ② inline · inline-block 사이에는 HTML 의 줄바꿈이 **공백 한 칸(약 4px)** 으로 그려져 margin 합보다 넓다 (16 → 20px). 📝 p.32 inline-block 기본 태그의 `<img>` → 기본값은 **inline** (대체 요소라 크기 지정이 될 뿐 · button · input · select 는 inline-block 맞음).

---

## 정리

| | block | inline | inline-block |
|---|---|---|---|
| 기본 태그 | div · p · h1 · ul · section (li 는 list-item) | span · a · strong · em · img | button · input · select · textarea |
| 줄 | 한 줄 독점 | 나란히 · 글자 단위로 쪼개짐 | 나란히 · 상자 통째로 |
| width / height | 적용 | 무시 | 적용 |
| 위아래 margin | 적용 (세로로 붙으면 겹침) | 무시 | 적용 |
| 위아래 padding | 적용 | 칠해지지만 줄 높이 그대로 | 적용 |

| 규칙이 부딪칠 때 | 박스 크기 |
|---|---|
| ① `!important` → ② 명시도 (인라인 > id > class > 태그 > 전체) → ③ 나중 것 | content-box : width + padding + border / border-box : width 가 전부 · 안쪽이 줄어듦 |

## 🔁 복습

**수업 파일 · 교재에서 고친 부분**
- [x] `start.html` : '빨간색(red)으로 출력됩니다' → 인라인 `style="color:aqua"` 때문에 실제로는 aqua · `빨강고` → 빨갛고
- [x] `display-style.css` : `background-color: #f8fafc;;` 세미콜론 2개 (동작은 같음)
- [x] 교재 p.5 : 세미콜론은 `속성: 값;` 에만 → @규칙(`@import …;`)에도 사용 · 마지막 선언 뒤는 생략 가능 · 중간에 빠지면 두 선언 모두 무효
- [x] 교재 p.8 : `p.blue` → 모든 p 가 아니라 class="blue" 인 p 만
- [x] 교재 p.12~13 : `(. red-text)` · `(# main-header)` → 기호 뒤 띄어쓰기 금지 (규칙이 버려짐)
- [x] 교재 p.15~16 : '좁은 범위' → (id, class, 태그) 개수 비교 · '!important 는 모든 규칙 무시' → !important 끼리는 다시 명시도
- [x] 교재 p.19 : 16진수 '1부터 16' → 0부터 15
- [x] 교재 p.21 : 둥근 따옴표 `‘ ’` → 곧은 따옴표 (선언 무효 + 다음 줄 · 다음 규칙까지 사라질 수 있음)
- [x] 교재 p.22 : font-weight 는 normal · bold 외에 100~900
- [x] 교재 p.25 : `설정;` · `8px;}}` 오타 · '동심원' → 원 · 타원
- [x] 교재 p.27 : `margin: 0 auto` 는 너비가 정해진 block 일 때만
- [x] 교재 p.32 : `<img>` 기본 display 는 inline

**직접 해본 것**
- 파이썬(Playwright)으로 Chromium 을 띄워 수업 HTML 3개의 계산값 · 위치 · 크기를 재고 화면을 캡처
- 같은 문장에 규칙을 하나씩 더하며 이기는 쪽 확인 · 진짜 외부 파일로 `<style>` / `<link>` 순서 바꾸기 · `!important` 끼리 · 인라인 `!important`
- 둥근 따옴표 버그를 여러 줄 / 한 줄 두 가지로 재현 · 띄어쓴 선택자가 버려지는 것을 `cssRules` 개수로 확인
- 박스 4겹을 실제 화면 위에 겹쳐 그리기 · padding 을 바꿔 가며 box-sizing 비교 · `width: 50%` 두 개 실험
- 마진 겹침 · inline-block 사이 공백 · inline 의 margin-top / padding · 태그별 기본 display · 부모 폭에 따른 줄바꿈을 숫자로 확인

**막혔던 부분 / 질문**
- [ ] 마진 겹침은 부모와 첫 자식 사이에서도 일어난다 — `section` 의 padding 을 0 으로 하면 `.box-model` 의 margin 은 어떻게 될까?
- [ ] inline-block 사이 공백을 없애는 가장 깔끔한 방법은? (태그 붙여 쓰기 · `font-size: 0` · `display: flex`)
- [ ] 다음 시간 position(static · relative · absolute · fixed)은 박스 모델의 margin 과 어떻게 다를까? (교재 p.35~40)
- [ ] 고급 선택자(자손 · 자식 · 형제 · 속성 · 가상 클래스)의 명시도는 어떻게 셀까? (교재 p.41~47)

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- MDN — [CSS 소개](https://developer.mozilla.org/ko/docs/Learn_web_development/Core/Styling_basics) · [명시도(Specificity)](https://developer.mozilla.org/ko/docs/Web/CSS/Specificity) · [캐스케이드](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_cascade/Cascade) · [`!important`](https://developer.mozilla.org/en-US/docs/Web/CSS/important)
- MDN — [박스 모델](https://developer.mozilla.org/ko/docs/Learn_web_development/Core/Styling_basics/Box_model) · [`box-sizing`](https://developer.mozilla.org/ko/docs/Web/CSS/box-sizing) · [마진 겹침](https://developer.mozilla.org/ko/docs/Web/CSS/CSS_box_model/Mastering_margin_collapsing) · [`display`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/display) · [대체 요소](https://developer.mozilla.org/ko/docs/Web/CSS/Replaced_element)
- MDN — [`line-height`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/line-height) · [`font-family`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/font-family) · [`font-weight`](https://developer.mozilla.org/ko/docs/Web/CSS/font-weight) · [`border-radius`](https://developer.mozilla.org/ko/docs/Web/CSS/border-radius)
- 명세 — [CSS Cascading and Inheritance Level 4](https://www.w3.org/TR/css-cascade-4/) · [Selectors Level 4 — Specificity](https://www.w3.org/TR/selectors-4/#specificity-rules) · [CSS Syntax Level 3 (오류 복구)](https://www.w3.org/TR/css-syntax-3/)
- 도구 — [Live Server (VS Code)](https://marketplace.visualstudio.com/items?itemName=ritwickdey.LiveServer) · [Chrome DevTools — CSS 보기 · 수정](https://developer.chrome.com/docs/devtools/css) · [Playwright for Python](https://playwright.dev/python/)
