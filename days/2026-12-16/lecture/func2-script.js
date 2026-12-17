// 함수 정의
function calcSum(n) {
    let sum = 0;
    for (let i=1;i<=n;i++) {
        // sum = sum + i 
        sum += i
    }
    console.log(`1부터 ${n}까지 더하면 ${sum}입니다.`);
}

// 함수 실행
calcSum(20);