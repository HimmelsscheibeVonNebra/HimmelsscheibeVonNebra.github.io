# 18주차 종합 실습 · 다항식 곱의 계수, 값으로 검산하기, 역수 급수로 세기
from collections import Counter
from itertools import product

LEFT, RIGHT = [1, 1, 1], [1, 1]                                 # 실험 1 · 판서 예제 (낮은 차수부터)
A, B = [1, 1, 1], [1, 0, 1]                                     # 실험 2
COINS = [(1, 2), (3, 1)]                                        # 실험 3 · (금액, 최대 개수)
POINTS = (-2, -1, 0, 1, 2)                                      # 값으로 검산할 점
PARTS, N = (1, 2), 8                                            # 1과 2를 늘어놓아 n을 만드는 방법


def convolve(a, b, trace=False):
    result = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y
        if trace:
            print(f"  {x}·x^{i}까지 {result}")
    return result


def value(p, x):
    return sum(c * x ** k for k, c in enumerate(p))


def inverse(a, n):                                              # A·B = 1 이 되도록 b_0, b_1, … 을 차례로 정한다
    b = [1 // a[0]]
    for k in range(1, n + 1):
        b.append(-sum(a[i] * b[k - i] for i in range(1, min(k, len(a) - 1) + 1)) // a[0])
    return b


def ordered_sums(n):                                            # 독립 검산: 순서를 구별해 직접 늘어놓는다
    return [()] if n == 0 else [(p,) + rest for p in PARTS if p <= n for rest in ordered_sums(n - p)]


print(f"[1] {LEFT} × {RIGHT}: 차수의 합이 같은 쌍을 모은다")
coefficients = []
for degree in range(len(LEFT) + len(RIGHT)):
    pairs = [(i, degree - i) for i in range(len(LEFT)) if 0 <= degree - i < len(RIGHT)]
    coefficients.append(sum(LEFT[i] * RIGHT[j] for i, j in pairs))
    print(f"  x^{degree}: 쌍 {pairs} → 계수 {coefficients[-1]}")
assert coefficients[:-1] == convolve(LEFT, RIGHT) and coefficients[-1] == 0

print(f"[2] {A} × {B}: 왼쪽 항을 하나씩 곱해 더한다")
result = convolve(A, B, trace=True)
va, vb = [value(A, x) for x in POINTS], [value(B, x) for x in POINTS]
print(f"  점 {POINTS}의 값 {va} × {vb}\n  점별 곱 {[p * q for p, q in zip(va, vb)]} = 결과의 값 {[value(result, x) for x in POINTS]}")
assert len(result) == len(A) + len(B) - 1 and [p * q for p, q in zip(va, vb)] == [value(result, x) for x in POINTS]
for a, b in product(product(range(3), repeat=3), repeat=2):     # 100을 넣은 정수 곱의 자리를 읽어 검산
    whole = value(a, 100) * value(b, 100)
    assert convolve(a, b) == [whole // 100 ** k % 100 for k in range(5)]
print("  계수가 0~2이고 길이가 3인 729쌍이 정수 곱의 자릿값과 일치")

print("[3] 동전을 직접 골라 금액 세기")
counts = Counter(sum(c * k for (c, _), k in zip(COINS, pick)) for pick in product(*(range(m + 1) for _, m in COINS)))
print(" ", dict(sorted(counts.items())))

denominator = [1] + [-(k in PARTS) for k in range(1, max(PARTS) + 1)]
series = inverse(denominator, N)
print(f"[4] {denominator}의 역수 급수: 계수는 {PARTS}를 순서대로 늘어놓아 n을 만드는 방법의 수")
for n in range(N + 1):
    ways = ordered_sums(n)
    print(f"  n={n} 계수 {series[n]:2d}  직접 열거 {len(ways):2d}개 {['+'.join(map(str, w)) for w in ways] if 0 < n < 5 else ''}")
    assert len(ways) == series[n]
assert convolve(denominator, series)[:N + 1] == [1] + [0] * N   # 역연산: 다시 곱하면 1

print("[5] 거짓 주장 '곱의 계수는 같은 차수끼리 곱하면 된다'의 반례 찾기")
candidates = [(a, b) for a in product((0, 1), repeat=2) for b in product((0, 1), repeat=2)]
bad = [(a, b) for a, b in candidates if convolve(a, b) != [x * y for x, y in zip(a, b)] + [0]]
print(f"  계수가 0, 1이고 길이가 2인 16쌍 중 반례 {len(bad)}개")
for a, b in (bad[0], bad[-1]):
    print(f"  {list(a)}·{list(b)}: 주장 {[x * y for x, y in zip(a, b)] + [0]}, 실제 {convolve(a, b)}")
assert ((1, 1), (1, 1)) in bad
print("PASS 합성곱을 값과 정수 곱으로, 역수 급수를 직접 열거로 확인했다")
