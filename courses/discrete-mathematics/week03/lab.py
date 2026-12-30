# 3주차 종합 실습 · 나머지류, 그룹 합치기, 약수 관계와 관계의 전수 검사
from itertools import product

UNIVERSE, MOD = range(9), 3                # 1단계
VERTICES, EDGES = 5, [(0, 1), (2, 3), (1, 2)]   # 2단계
ITEMS = [1, 2, 3, 6]                       # 3단계: 약수 관계
SIZE = 3                                   # 종합: 원소가 SIZE 개인 집합의 모든 관계

def related(a, b):
    return a % MOD == b % MOD

def properties(rel, items):                # 반사, 대칭, 추이를 정의대로 검사한다
    return (all((a, a) in rel for a in items),
            all((b, a) in rel for a, b in rel),
            all((a, d) in rel for a, b in rel for c, d in rel if b == c))

# %% 1단계 · 나머지류 만들기
print(f"[1단계] {MOD}으로 나눈 나머지류")
classes = []
for x in UNIVERSE:                         # 대표와 비교해 들어갈 류를 찾는다
    home = next((c for c in classes if related(x, c[0])), None)
    if home is None:
        classes.append(home := [])
    home.append(x)
for c in classes:
    print(f"  대표 {c[0]}: {c}")
rel = {(a, b) for a in UNIVERSE for b in UNIVERSE if related(a, b)}
assert sorted(x for c in classes for x in c) == sorted(UNIVERSE)       # 빠짐과 겹침이 없다
assert rel == {(a, b) for c in classes for a in c for b in c}          # 분할에서 관계를 되살린다
print("  반사, 대칭, 추이:", properties(rel, UNIVERSE), f" 관계 {len(rel)}쌍을 조각 {len(classes)}개로 저장")
assert properties(rel, UNIVERSE) == (True, True, True)

# %% 2단계 · 간선과 그룹 합치기
def reachable(start, edges):               # 독립 검산: 간선을 따라 직접 걸어 본다
    seen, stack = {start}, [start]
    while stack:
        u = stack.pop()
        for a, b in edges:
            for v in ((b,) if a == u else (a,) if b == u else ()):
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
    return seen

print("[2단계] 간선을 하나씩 넣는다")
groups = [{i} for i in range(VERTICES)]
for step, (u, v) in enumerate(EDGES, 1):
    left = next(s for s in groups if u in s)
    right = next(s for s in groups if v in s)
    if left is not right:
        groups = [s for s in groups if s is not left and s is not right] + [left | right]
    print(" ", (u, v), sorted(map(sorted, groups)), f"성분 {len(groups)}개" + ("" if left is not right else ", 합치기 없음"))
    assert all(reachable(x, EDGES[:step]) == s for s in groups for x in s)

# %% 3단계 · 부분순서와 대칭 비교
divides = {(a, b) for a in ITEMS for b in ITEMS if b % a == 0}
print("[3단계] 1이 6을 나눈다:", (1, 6) in divides, " 6이 1을 나눈다:", (6, 1) in divides)
hasse = [(a, b) for a in ITEMS for b in ITEMS if a != b and (a, b) in divides
         and not any((a, m) in divides and (m, b) in divides for m in ITEMS if m not in (a, b))]
print("하세 간선:", hasse)
closure = set(hasse) | {(a, a) for a in ITEMS}     # 역연산: 추이로 이어 원래 관계를 되살린다
while not (more := {(a, d) for a, b in closure for c, d in closure if b == c}) <= closure:
    closure |= more
assert closure == divides
assert all(a == b for a, b in divides if (b, a) in divides)            # 반대칭

# %% 종합 · 모든 관계에서 주장 검사
cells = list(product(range(1, SIZE + 1), repeat=2))
kinds = []
for bits in product((0, 1), repeat=len(cells)):
    r = {cell for cell, bit in zip(cells, bits) if bit}
    kinds.append((properties(r, range(1, SIZE + 1)), r))
equivalences = [r for kind, r in kinds if all(kind)]
partitions = {1: 1, 2: 2, 3: 5, 4: 15}     # 분할의 수
print(f"[종합] {SIZE}원소 관계 {len(kinds)}개 중 동치관계 {len(equivalences)}개")
assert len(equivalences) == partitions[SIZE]
broken = [r for (ref, sym, tra), r in kinds if sym and tra and not ref]
print(f"거짓 주장 '대칭이고 추이이면 반사': 반례 {len(broken)}개, 예 {[sorted(r) for r in broken[:3]]}")
print("PASS 분할과 동치관계가 서로를 되살리고, 반사는 대칭과 추이에서 나오지 않는다")
