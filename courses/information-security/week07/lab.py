# 7주차 실습: 작은 소수로 하는 교과서 RSA와 그 한계
from math import gcd

P, Q, E = 61, 53, 17
MESSAGE = 65


def keygen(p, q, e):
    n, phi = p * q, (p - 1) * (q - 1)
    assert gcd(e, phi) == 1
    return n, phi, pow(e, -1, phi)          # d = e 의 mod phi 역원


def factor(n):
    """시험 나눗셈. n 이 작으면 금방 끝난다."""
    f = 3
    while n % f:
        f += 2
    return f, n // f, (f - 1) // 2          # 마지막 값은 나눠 본 횟수


n, phi, d = keygen(P, Q, E)
print(f"n = {P} x {Q} = {n},  phi = {phi},  공개키 (n, e) = ({n}, {E}),  개인키 d = {d}")
assert (n, phi, d) == (3233, 3120, 2753)

c = pow(MESSAGE, E, n)
print(f"암호화  {MESSAGE}^{E} mod {n} = {c}")
print(f"복호화  {c}^{d} mod {n} = {pow(c, d, n)}")
assert c == 2790 and pow(c, d, n) == MESSAGE

signature = pow(MESSAGE, d, n)
print(f"서명    {MESSAGE}^{d} mod {n} = {signature},  검증 {signature}^{E} mod {n} = {pow(signature, E, n)}")
assert pow(signature, E, n) == MESSAGE and pow(signature + 1, E, n) != MESSAGE

print("\n교과서 RSA(패딩 없음)의 한계")
# 1. 결정적이다: 같은 평문은 늘 같은 암호문 -> 후보가 적으면 공개키로 다 암호화해 보고 맞춘다
candidates = {"예": 1, "아니오": 2, "보류": 3}
table = {pow(m, E, n): word for word, m in candidates.items()}
intercepted = pow(candidates["아니오"], E, n)
print(f"1. 가로챈 암호문 {intercepted} -> 후보 표 {table} 에서 '{table[intercepted]}'")
assert table[intercepted] == "아니오"

# 2. 곱셈 구조가 남는다: 암호문에 2^e 를 곱하면 평문이 2배가 된다
doubled = c * pow(2, E, n) % n
print(f"2. {c} x 2^{E} mod {n} = {doubled} 를 복호화하면 {pow(doubled, d, n)} (= 2 x {MESSAGE})")
assert pow(doubled, d, n) == 2 * MESSAGE

# 3. n 이 작으면 인수분해로 개인키가 나온다
p, q, tries = factor(n)
recovered = pow(E, -1, (p - 1) * (q - 1))
print(f"3. {n} = {p} x {q} (시험 나눗셈 {tries}번) -> d = {recovered}")
assert recovered == d

print("실제 RSA 는 2048비트 이상의 n 과 무작위 패딩(OAEP, PSS)을 쓴다")
print(f"PASS n={n}, d={d}, 65의 암호문 {c}, 서명 {signature}, 패딩 없는 RSA의 한계 3가지")
