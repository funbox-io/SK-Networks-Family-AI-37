// 1. 콜백 함수로 사용할 함수 정의
function greet(name) {
    console.log(`안녕하세요, ${name}님!`)
}

// 2. 다른 함수를 매개 변수로 받는 함수(main) 정의
function processUserInput(callback) {
    // 지역 변수 생성
    const userName = "홍길동";

    // 매개 변수로 받은 함수를 내부에서 호출(실행)
    // 콜백 함수의 매개 변수에 적절한 입력값 전달
    callback(userName);
}

//  3. 함수(main) 실행 -> 매개 변수 'callback'에 적절한 값 입력
// 매개 변수 'callback'에 적절한 값 -> 또 다른 함수
processUserInput(greet);