# 1주차 종합 실습 · 양화사의 순서, 정렬 명세, 유한 검증의 범위
from collections import Counter
from itertools import product

DOMAIN = [0, 1]                            # 1단계: x 와 y 의 영역
ORIGINAL = [2, 1, 1]                       # 2단계: 정렬할 입력
RESULTS = [[], [1, 2, 2], [1, 1, 2]]       # 2단계: 검사할 출력 후보
MAX_LEN, VALUES = 3, 2                     # 3단계: 길이 0~MAX_LEN, 원소 0~VALUES-1


# %% 1단계 · 양화 순서 비교
def forall_exists(true_pairs):             # ∀x∃y: x 마다 증인 y 가 있는가
    return all(any((x, y) in true_pairs for y in DOMAIN) for x in DOMAIN)


def exists_forall(true_pairs):             # ∃y∀x: y 하나가 모든 x 에 통하는가
    return any(all((x, y) in true_pairs for x in DOMAIN) for y in DOMAIN)


print("[1단계] 술어 y = x")
equal = {(x, x) for x in DOMAIN}
for x in DOMAIN:
    print(f"  x={x}: 증인 y = {[y for y in DOMAIN if (x, y) in equal]}")
for y in DOMAIN:
    print(f"  공통 증인 후보 y={y}: 실패하는 x = {[x for x in DOMAIN if (x, y) not in equal]}")
print("∀x∃y, ∃y∀x:", (forall_exists(equal), exists_forall(equal)))

pairs, n = list(product(DOMAIN, repeat=2)), len(DOMAIN)
tables = [{p for p, bit in zip(pairs, bits) if bit} for bits in product((0, 1), repeat=len(pairs))]
fe, ef = [t for t in tables if forall_exists(t)], [t for t in tables if exists_forall(t)]
print(f"진리표 {len(tables)}개 중 ∀x∃y 참 {len(fe)}개, ∃y∀x 참 {len(ef)}개")
assert len(fe) == (2**n - 1)**n            # 행마다 비어 있지 않다
assert len(ef) == 2**(n * n) - (2**n - 1)**n   # 전체에서 '꽉 찬 열이 없는 표'를 뺀다
assert all(forall_exists(t) for t in ef)   # ∃y∀x 이면 ∀x∃y
broken = [t for t in fe if not exists_forall(t)]
print(f"거짓 주장 '∀x∃y 이면 ∃y∀x': 반례 {len(broken)}개, 첫 반례의 참인 (x,y) = {sorted(broken[0]) if broken else '없음'}")


# %% 2단계 · 약한 정렬 명세 깨기
def ordered(xs):
    return all(a <= b for a, b in zip(xs, xs[1:]))


def same_items(xs, ys):
    return Counter(xs) == Counter(ys)


print("[2단계] 입력", ORIGINAL)
for result in RESULTS:
    print(" ", result, "순서", ordered(result), "원소 보존", same_items(ORIGINAL, result))
symbols = sorted(set(ORIGINAL))
outputs = [list(r) for k in range(len(ORIGINAL) + 1) for r in product(symbols, repeat=k)]
weak = [r for r in outputs if ordered(r)]
strong = [r for r in weak if same_items(ORIGINAL, r)]
print(f"  출력 후보 {len(outputs)}개: 순서만 검사하면 {len(weak)}개 통과, 두 조건이면 {len(strong)}개 {strong}")
assert strong == [sorted(ORIGINAL)]


# %% 3단계 · 유한 검증 범위 표시
def drop_duplicates(xs):                   # 중복을 잃는 구현
    return sorted(set(xs))


def late_bug(xs):                          # 길이 4 부터 원소를 잃는 구현
    return sorted(xs)[:3]


inputs = [list(xs) for k in range(MAX_LEN + 1) for xs in product(range(VALUES), repeat=k)]
print("[3단계] 길이별 입력 수", [VALUES**k for k in range(MAX_LEN + 1)], "합계", len(inputs))
assert len(inputs) == sum(VALUES**k for k in range(MAX_LEN + 1))
print(len(inputs), "개 입력에서 결과 길이 보존:", all(len(sorted(xs)) == len(xs) for xs in inputs))
for name, algorithm in (("sorted", sorted), ("drop_duplicates", drop_duplicates), ("late_bug", late_bug)):
    bad = [xs for xs in inputs if not (ordered(algorithm(xs)) and same_items(xs, algorithm(xs)))]
    print(f"  {name:16s} 실패 {len(bad):2d}건, 첫 반례 {bad[0] if bad else '없음'}")
    assert algorithm is not sorted or not bad
print("PASS 양화사의 순서와 정렬 명세를 전수 검사했다. 반례가 없다는 말은 검사한 범위까지만 뜻한다")
