# 10주차 종합 실습 · 대우와 역, 탐욕의 반례 찾기, 교환 논증
from itertools import permutations, product

COINS, TARGET = (1, 3, 4), 6               # 2단계: 액면가와 금액
SYSTEMS = ((1, 3, 4), (1, 5, 8), (1, 5, 10, 50))   # 2단계: 비교할 동전 체계
SCAN = 120                                 # 반례를 찾을 금액의 상한
JOBS = (3, 1, 2)                           # 교환: 작업 시간
ACTIVITIES = [(0, 10), (1, 2), (2, 3)]     # 3단계: (시작, 종료)

# %% 1단계 · 대우와 역 확인
def implies(p, q):
    return not p or q

print("[1단계] P, Q, P→Q, 역 Q→P")
for p, q in product((False, True), repeat=2):
    original, contrapositive = implies(p, q), implies(not q, not p)
    assert original == contrapositive
    print(p, q, original, "역", implies(q, p))
numbers = range(1, 101)
assert all(implies(n % 4 == 0, n * n % 4 == 0) for n in numbers)
broken = [n for n in numbers if not implies(n * n % 4 == 0, n % 4 == 0)]
print(f"거짓 주장 'n²이 4의 배수이면 n도 4의 배수': 1~100 의 반례 {len(broken)}개, 앞의 셋 {broken[:3]}")

# %% 2단계 · 탐욕 반례 구성
def greedy(coins, amount):
    picked = []
    for coin in sorted(coins, reverse=True):
        number, amount = divmod(amount, coin)
        picked.extend([coin] * number)
    return picked

def optimal_counts(coins, limit):          # 금액 x 를 만드는 가장 적은 동전 수
    best = [0] + [limit + 1] * limit
    for x in range(1, limit + 1):
        best[x] = min((best[x - c] + 1 for c in coins if c <= x), default=limit + 1)
    return best

def reach(coins, limit):                   # 독립 검산: 동전을 한 개씩 늘리며 만들 수 있는 금액을 넓힌다
    first, layer, k = {0: 0}, {0}, 0
    while layer:
        k += 1
        layer = {x + c for x in layer for c in coins if x + c <= limit} - first.keys()
        first.update((x, k) for x in layer)
    return first

optimal = optimal_counts(COINS, TARGET)
print("[2단계] 액면가", COINS)
for x in range(1, TARGET + 1):
    print(f"  금액 {x}: 탐욕 {greedy(COINS, x)}, 최적 {optimal[x]}개")
print("탐욕", greedy(COINS, TARGET), "최적 개수", optimal[TARGET])
print(f"거짓 주장 '탐욕은 항상 최적이다': 금액 1~{SCAN} 에서 찾은 가장 작은 반례")
for coins in SYSTEMS:
    best = optimal_counts(coins, SCAN)
    assert reach(coins, SCAN) == dict(enumerate(best))
    bad = [x for x in range(1, SCAN + 1) if len(greedy(coins, x)) != best[x]]
    found = f"금액 {bad[0]}: 탐욕 {greedy(coins, bad[0])}, 최적 {best[bad[0]]}개" if bad else "없음"
    print(f"  {coins}: {found} (실패 {len(bad)}건)")

# %% 교환 · 이웃한 두 일을 바꾸면
def finish_sum(jobs):                      # 완료 시각의 합
    return sum(sum(jobs[:k + 1]) for k in range(len(jobs)))

print("[교환] 작업", JOBS, "완료 시각 합", finish_sum(JOBS))
order = list(JOBS)
while bad := [i for i in range(len(order) - 1) if order[i] > order[i + 1]]:
    i, a, b, before = bad[0], order[bad[0]], order[bad[0] + 1], finish_sum(order)
    order[i], order[i + 1] = b, a          # 잘못된 이웃을 바꾸면 정확히 a-b 만큼 준다
    print(f"  이웃 {a}, {b} 교환 → {order}, 합 {before} → {finish_sum(order)}")
    assert before - finish_sum(order) == a - b
assert finish_sum(order) == min(map(finish_sum, permutations(JOBS)))

# %% 3단계 · 반례의 가정 검사
earliest_start = min(ACTIVITIES)
compatible = [(a, b) for a in ACTIVITIES for b in ACTIVITIES if a[1] <= b[0]]
print("[3단계] 활동", ACTIVITIES)
print("가장 빠른 시작", earliest_start, "활동 두 개가 가능한 쌍", compatible)
assert all(start < end for start, end in ACTIVITIES)       # 반례도 입력의 가정을 지켜야 한다
print("PASS 대우는 원래 함의와 같고, 역과 탐욕의 일반 주장은 가장 작은 반례로 깨진다")
