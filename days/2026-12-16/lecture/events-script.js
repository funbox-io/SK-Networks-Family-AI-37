// 1. 메모리에 이미 생성된 DOM 객체 찾기 (탐색)
const form = document.querySelector("#item-form");
const input = document.querySelector("#item-input");
const list = document.querySelector("#item-list");


// 2. 폼 제출(submit) 이벤트: 새 항목 DOM 객체 생성 및 추가
form.addEventListener("submit", (event) => {
  // [핵심] 폼 제출 시 페이지가 새로고침되는 브라우저 기본 동작 차단
  event.preventDefault();

  const value = input.value.trim();
  if (!value) {
    console.warn("[경고] 빈 값은 추가할 수 없습니다.");
    return;
  }

  // (1) 새로운 DOM 객체 생성
  const li = document.createElement("li");
  const span = document.createElement("span");
  const deleteBtn = document.createElement("button");

  // (2) 생성된 DOM 객체의 멤버 변수(프로퍼티) 설정
  span.textContent = value;
  deleteBtn.type = "button";
  deleteBtn.className = "delete-btn";
  deleteBtn.textContent = "삭제";

  // (3) 삭제 버튼 객체에 클릭(click) 이벤트 리스너 직접 부착
  deleteBtn.addEventListener("click", () => {
    li.remove(); // 부모 li 객체를 메모리(DOM)에서 제거
    console.log(`[DELETE] 항목 삭제 완료: "${value}"`);
  });

  // (4) DOM 트리에 조립하여 화면에 반영
  li.append(span, deleteBtn);
  list.appendChild(li);
  console.log(`[SUBMIT] 새로운 항목 추가: "${value}"`);

  // (5) 입력창 멤버 변수 초기화 및 포커스 유지
  input.value = "";
  input.focus();
});

// 3. 실시간 입력(input) 이벤트: InputEvent의 e.target.value 확인
input.addEventListener("input", (event) => {
  console.log(`[INPUT] 현재 입력값: ${event.target.value}`);
});

// 4. 키보드(keydown) 이벤트: KeyboardEvent의 e.key 확인
input.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    input.value = "";
    console.log("[KEYDOWN] ESC 키가 눌려 입력창을 초기화했습니다.");
  }
});