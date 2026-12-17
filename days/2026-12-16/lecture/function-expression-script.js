// 함수 표현식 작성
let sum = function (a,b) {
    return a+b;
}

// 함수 표현식 실행: 변수를 함수처럼 사용한다!!!
const output1 = sum(10,20)

// 재할당 실행
const output2 = sum(20,300)

// 결과 출력
console.log(`첫 번째 실행 결과: ${output1}`)
console.log(`두 번째 실행 결과: ${output2}`)