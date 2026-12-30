# 2주차 종합 실습 · 집합과 멀티셋, 버킷 충돌, 작은 함수의 전수 열거
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb, perm

A, B = [1, 2, 2, 4], [2, 2, 3]             # 1단계: 중복이 든 두 리스트
KEYS, BUCKETS = range(9), 4                # 2단계: 키와 버킷 수
DOM, COD = 2, 3                            # 3단계: 자세히 볼 정의역·공역의 크기
MAX_SIZE = 4                               # 3단계: 표로 검산할 크기의 상한

# %% 1단계 · 자료 표현 바꾸기
print("[1단계] 값  A의 개수  B의 개수  집합 교집합  멀티셋 교집합")
ca, cb = Counter(A), Counter(B)
for x in sorted(set(A) | set(B)):
    print(f"  {x:5d}{ca[x]:9d}{cb[x]:10d}{int(x in A and x in B):12d}{min(ca[x], cb[x]):14d}")
print("집합 교집합:", set(A) & set(B))
print("멀티셋 교집합:", ca & cb)
rest, matched = list(B), []                # 독립 검산: A 의 원소를 B 에서 하나씩 지우며 짝짓는다
for x in A:
    if x in rest:
        rest.remove(x)
        matched.append(x)
assert Counter(matched) == ca & cb

subsets = [set(c) for k in range(3) for c in combinations((1, 2), k)]
broken = [(a, b, c) for a, b, c in product(subsets, repeat=3) if (a - b) - c != a - (b - c)]
print(f"거짓 주장 '(A-B)-C = A-(B-C)': {len(subsets)**3}쌍 중 반례 {len(broken)}개")
a, b, c = broken[0]
print(f"  첫 반례 A={sorted(a)} B={sorted(b)} C={sorted(c)}: 왼쪽 {sorted((a - b) - c)}, 오른쪽 {sorted(a - (b - c))}")
assert all(a & c for a, b, c in broken) and len(broken) == 8**2 - 6**2   # A 와 C 가 만날 때만 다르다

# %% 2단계 · 치역과 충돌 구하기
buckets = defaultdict(list)
print(f"[2단계] f(k) = k mod {BUCKETS}")
for key in KEYS:
    home = buckets[key % BUCKETS]
    if home:
        print(f"  키 {key} → 버킷 {key % BUCKETS}: 먼저 온 키 {home}, 충돌")
    home.append(key)
print(dict(buckets), "최대 적재:", max(map(len, buckets.values())))
collisions = len(KEYS) - len(buckets)
print(f"  치역 크기 {len(buckets)}, 빈 버킷 {BUCKETS - len(buckets)}, 충돌 {collisions}번, "
      f"단사 {collisions == 0}, 전사 {len(buckets) == BUCKETS}")
assert collisions == sum(len(v) - 1 for v in buckets.values())


# %% 3단계 · 모든 작은 함수 열거
def onto_formula(m, n):                    # 빠진 값이 있는 함수를 포함배제로 뺀다
    return sum((-1)**j * comb(n, j) * (n - j)**m for j in range(n + 1))


functions = list(product(range(COD), repeat=DOM))
print(f"[3단계] {DOM}원소 → {COD}원소")
for f in functions[:4]:
    print(f"  f = {f}: 치역 {sorted(set(f))}, 단사 {len(set(f)) == DOM}, 전사 {len(set(f)) == COD}")
print("전체", len(functions), "단사", sum(len(set(f)) == DOM for f in functions),
      "전사", sum(len(set(f)) == COD for f in functions))
print("  m→n    전체  단사  전사  전단사")
for m, n in product(range(1, MAX_SIZE + 1), repeat=2):
    images = [len(set(f)) for f in product(range(n), repeat=m)]
    one, onto = sum(s == m for s in images), sum(s == n for s in images)
    both = sum(s == m == n for s in images)
    assert (len(images), one, onto) == (n**m, perm(n, m), onto_formula(m, n))
    if m == n:                             # 크기가 같으면 단사와 전사가 같은 함수들이다
        assert one == onto == both
    if m == n or (m, n) in ((4, 2), (2, 4)):
        print(f"  {m}→{n} {len(images):7d}{one:6d}{onto:6d}{both:7d}")
print("PASS 멀티셋·차집합·충돌 수와 작은 함수의 단사·전사 개수가 모두 공식과 일치한다")
