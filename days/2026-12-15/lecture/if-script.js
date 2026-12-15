// 1. 테스트할 나이 변수 선언
const age = 15;

// 2. 나이 범위에 따른 버스 요금 판별 시스템
if (age >= 19) {
    console.log("성인입니다. 요금은 1,250원입니다.");
} else if (age >= 13 && age <= 18) {
    console.log("청소년입니다. 요금은 720원입니다.");
} else {
    console.log("어린이입니다. 요금은 450원입니다.");
}
