// 1) Object (파이썬의 dict 구조)
const user = {
    name: "홍길동",
    age: 25
};

console.log("Object 전체:", user);
console.log("이름 추출: ", user["name"]);
console.log("이름 추출: ", user.name);

// 2) Array (겉으로는 리스트처럼 보이지만 본질은 인덱스를 key로 가지는 특수한 Object 자료형)
const fruits = ["apple", "banana", "cherry"];

console.log("Array 전체: ", fruits);
console.log("인덱스 문자열로 데이터 꺼내기:", fruits["0"]);