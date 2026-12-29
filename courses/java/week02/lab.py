# 2주차 모형: int 의 32비트 감김, 정수 나눗셈과 나머지, 강제 변환, 문자열 풀
# 파이썬 정수는 크기 제한이 없으므로 Java 의 int/byte 규칙을 함수로 옮겨 놓았다.
MAX_INT, MIN_INT = 2**31 - 1, -2**31
SECONDS = 3725          # 시:분:초로 바꿀 값
LATE_DAYS = 45          # 연체 일수

def to_int(x):          # 32비트 2의 보수로 감기 (int 연산 결과)
    return (x + 2**31) % 2**32 - 2**31

def to_byte(x):         # (byte) 강제 변환: 아래 8비트만 남긴다
    return (x + 128) % 256 - 128

def jdiv(a, b):         # Java 의 / : 0 쪽으로 버림
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q

def jmod(a, b):         # Java 의 % : 부호가 피제수(a)를 따른다
    return a - jdiv(a, b) * b

print("식                      Java 결과")
rows = [("MAX_VALUE + 1", to_int(MAX_INT + 1)), ("MIN_VALUE - 1", to_int(MIN_INT - 1)),
        ("46341 * 46341", to_int(46341 * 46341)), ("(byte) 200", to_byte(200)),
        ("7 / 2", jdiv(7, 2)), ("-7 / 2", jdiv(-7, 2)), ("-7 % 2", jmod(-7, 2)), ("7 % -2", jmod(7, -2)),
        ("(int) 3.99", int(3.99)), ("(int) -3.99", int(-3.99)), ("0.1 + 0.2", 0.1 + 0.2)]
for expr, value in rows:
    print(f"{expr:<22}  {value}")
assert to_int(MAX_INT + 1) == MIN_INT and to_int(MIN_INT - 1) == MAX_INT
assert (jdiv(-7, 2), jmod(-7, 2), -7 // 2, -7 % 2) == (-3, -1, -4, 1)   # 파이썬과 다르다
assert all(jdiv(a, b) * b + jmod(a, b) == a for a in range(-9, 10) for b in (-3, -2, 2, 3))

h, m, s = jdiv(SECONDS, 3600), jdiv(jmod(SECONDS, 3600), 60), jmod(SECONDS, 60)
fee = min(LATE_DAYS * 100, 3000)
print(f"{SECONDS}초 = {h:02d}:{m:02d}:{s:02d},  연체 {LATE_DAYS}일 = 연체료 {fee:,}원")
assert h * 3600 + m * 60 + s == SECONDS and fee <= 3000

# 문자열 풀 모형: 리터럴은 풀에서 같은 객체를 받고, new String 은 매번 새 객체를 만든다.
heap, pool = {}, {}

def new_string(text):
    ref = f"@{len(heap) + 1}"
    heap[ref] = text
    return ref

def literal(text):
    if text not in pool:
        pool[text] = new_string(text)
    return pool[text]

a, b, c = literal("java"), literal("java"), new_string("java")
d = literal(heap[c])                    # c.intern()
print(f'a="java" {a}   b="java" {b}   c=new String("java") {c}   c.intern() {d}')
print(f"a == b: {a == b}   a == c: {a == c}   a.equals(c): {heap[a] == heap[c]}   a == c.intern(): {a == d}")
assert a == b and a != c and heap[a] == heap[c] and a == d
print(f"PASS int 감김, 0 쪽 버림 나눗셈, {SECONDS}초 = {h:02d}:{m:02d}:{s:02d}, 문자열 풀의 == 과 equals")
