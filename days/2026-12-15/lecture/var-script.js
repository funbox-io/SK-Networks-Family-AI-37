console.log("--- let, const 차이점 실습 ---");

// let - 재할당 가능(값을 변경하는 것이 가능) 변수
let currentLevel = 1;
currentLevel = 2; // 필요할 때 값을 바꿀 수 있습니다.
console.log("let 결과 (레벨 변경):", currentLevel);

// let - 중복 선언 불가능 (같은 이름의 변수 생성 불가능)
// 만약 아래 줄의 주석(//)을 지우면 VS Code와 브라우저에서 빨간 에러가 발생합니다.
// 에러 발생 이유: 이미 사용 중인 이름이라 선언 불가능 
// let currentLevel = 5; 

// const - 재할당 불가능 (변수에 입력 된 값 그대로 유지 -> 상수)
const PI = 3.14159;
console.log("const 결과 (원주율):", PI)

// 만약 아래 줄의 주석(//)을 지우면 값을 변경할 수 없다는 에러가 발생합니다.
// 에러 발생 이유: const는 재할당이 절대 불가능합니다.
// PI = 3.14; 
