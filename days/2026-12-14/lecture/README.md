# 2026-12-14 수업 실습 — CSS 1일차 : 스타일 적용 3가지 · 선택자 · 우선순위와 캐스케이딩 · 박스 모델 · box-sizing · display

| 파일 | 내용 |
|---|---|
| `start.html` · `style.css` | 수업 실습 원본 — 인라인 · 내부 · 외부 스타일, 태그 · 클래스 · 아이디 선택자, 우선순위 (교재 p.6~18) |
| `boxmodel.html` · `box-style.css` | 수업 실습 원본 — 박스 모델 4요소 · box-sizing 비교 (교재 p.23~28) |
| `display.html` · `display-style.css` | 수업 실습 원본 — display : block · inline · inline-block (교재 p.29~34) |
| [`css_selectors_cascade.ipynb`](./css_selectors_cascade.ipynb) | 교재 p.2~22 — 세미콜론 규칙 → **`start.html` 각 문장의 실제 색** → `p.blue` 범위 → 띄어쓴 선택자는 버려짐 → 명시도 계산 → **규칙을 하나씩 더하며 이기는 쪽 확인** → 내부 vs 외부 순서 → `!important` 끼리 → 헥스 색 → line-height 실측 → **둥근 따옴표 font-family 버그** → text-align · font-weight |
| [`css_box_model_display.ipynb`](./css_box_model_display.ipynb) | 교재 p.23~34 — **박스 모델 4겹 실측(240 → 280 → 292 → 340)** → box-sizing 300 vs 240 · 50% 두 개 실험 → border-style · radius 원 / 타원 → 여백 단축 표기 → `margin: 0 auto` 조건 → **display.html 실측** → 마진 겹침 · inline-block 사이 공백 → inline 의 위아래 margin / padding → 태그별 기본 display → 부모 폭에 따른 줄바꿈 |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 — 프레임마다 Chromium 으로 실제 렌더링한 화면 + 잰 값 |

교재 PDF(`화면구현교재.pdf`)는 올리지 않았다. 수업 HTML · CSS 파일은 받은 그대로(내용 수정 없음) 올렸고, 고칠 점은 노트북의 📝 에 적었다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| 표시 없음 | 정리 노트북에서 실제로 실행한 셀 — 파이썬에서 Playwright 로 Chromium 을 띄워 HTML 을 열고, 브라우저가 계산한 값(`getComputedStyle` · `getBoundingClientRect`)과 화면 캡처를 출력 (두 노트북 모두 끝까지 실행 · 오류 0) |
| `📝` | 수업 파일 · 교재에서 고친 부분 · 보충 |

## 실행 방법
1. 수업 방식 : VS Code **Live Server** 로 HTML 을 열고 F12 → Elements → Styles / Computed 탭에서 확인 (교재 p.3)
2. 노트북 : `pip install playwright matplotlib` → `python -m playwright install chromium` → 노트북과 같은 폴더에 HTML · CSS 6개 → 위에서부터 실행 (각 15초 안팎)
3. 정리 환경 : Python 3.13 · `playwright 1.63` (Chromium 158) · 화면 760px

## 결과 요약
| 실습 | 결과 |
|---|---|
| `start.html` 계산값 | 인라인 red 20px · 내부 `p.blue` blue · 외부 `p.green` **green** · `.red-text` div / p 모두 red · `#main-header` 배경 yellow · 마지막 문장 **aqua** (글은 '빨간색으로 출력' — 인라인 style 이 id 를 이김) |
| 세미콜론 | 마지막 선언 뒤 생략 → 정상 · 중간에 빠뜨림 → `color` · `font-size` **둘 다 무효** |
| 선택자 | `. red-text`(띄어쓰기) → 규칙 버려짐(2개 중 1개만 남음) · `.red-text` 2개(div · p) · `#main-header` 1개 · `p` 5개 |
| 명시도 | `*` (0,0,0) · `p` (0,0,1) · `p.green` (0,1,1) · `#main-title` (1,0,0) · `div p span` (0,0,3) < `.x` (0,1,0) |
| 규칙 더하기 | p → green · + class → blue · + id → red · + 인라인 → aqua · + class `!important` → **orange** |
| 순서 · !important | `p{blue} p{green}` → green · `<style>` 다음 `<link>` → 외부가, `<link>` 다음 `<style>` → 내부가 이김 · `!important` 끼리는 id 가 이김 · 인라인 `!important` 가 최종 |
| line-height | 16px × 1.5 → 줄 24px · 3줄 문단 72px / 2 → 32px · 96px |
| font-family 둥근 따옴표 | 여러 줄 : font-family + 다음 줄 font-size 무효(28 → 16px) · 한 줄 : 뒤 `.next` 규칙까지 사라짐 · 곧은 따옴표 : 정상 |
| 박스 모델 | Content 240×60 → Padding 280×100 → Border **292×112** (= getBoundingClientRect) → Margin 340×160 |
| box-sizing | content-box 300×84 / border-box 240×102 (Content 180 → 글자가 두 줄로) · `width: 50%` 2개 : content-box 448 → 넘침 / border-box 400 → 한 줄 |
| 여백 · 정렬 | `10px 20px 30px` → 위 10 · 좌우 20 · 아래 30 · `margin: 0 auto` : width 300 → 좌우 150 / width auto · inline → 가운데 아님 |
| display 실측 | block 220×50 세 줄 · inline 은 width 220 · height 100 무시 → 111×33 · inline-block 180×50 나란히 |
| 숨은 규칙 | block 세로 margin 12 + 12 → **12px**(마진 겹침) · inline-block 간격 16 → **20px** (태그 사이 공백 약 4px) · inline margin-top 50px → 이동 0 · padding 20px → 줄 높이 24 그대로 |
| 기본 display | block : div p h1 ul section · list-item : li · inline : span a strong em **img** · inline-block : button input select textarea |
