// 1. 일반 for문: 조건식을 만족하는 동안 반복
console.log("--- 1. 대기 번호 호출 시작 ---");

for (let i=1;i<=5;i++) {
    console.log("[창구 호출] 손님 번호: ", i)
}

// for ... of Array + continue; / break; 
// 목표: 배열 데이터 순회 및 제어
console.log("--- 2. 카페 주문 처리 시작 ---");

// 변수 생성
const orders = ["아메리카노", "품절", "카페라떼", "마감", "바닐라라떼"];

for (const menu of orders) {
    // 1) continue: 현재 순서만 건너뛰고 다음 반복으로 이동
    if (menu === "품절") {
        console.log("[건너뜀] 품절된 메뉴는 만들 수 없습니다.");
        continue;
    }

    // 2) break: 반복문 자체를 즉시 종료
    if (menu === "마감") {
        console.log("[종료] 영업이 마감되어 주문 처리를 중단합니다.");
        break;
    }

    // 정상 주문 처리
    console.log("[제조] 주문하신 메뉴를 만들고 있습니다:", menu);
}