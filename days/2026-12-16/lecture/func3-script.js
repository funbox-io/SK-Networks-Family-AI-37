// 함수 정의: 기본값(default) 설정
function multiple(a, b=5, c=10) {
    return a*b+c;
}

// 함수 실행: a=5, b=10, c=20
console.log(multiple(5,10,20))

// 함수 실행: a=10, b=5(default)
console.log(multiple(10,c=20))

// 함수 실행: a=10, b=5(default), c=10(default)
console.log(multiple(10))