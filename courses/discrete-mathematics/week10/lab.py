# %% 1단계 · 대우와 역 확인
from itertools import product
for p,q in product((False,True), repeat=2):
    original = not p or q
    contrapositive = q or not p
    assert original == contrapositive
    print(p,q,original, "역", not q or p)

# %% 2단계 · 탐욕 반례 구성
coins, target = (1,3,4), 6
remain, greedy = target, []
for coin in sorted(coins, reverse=True):
    number, remain = divmod(remain, coin)
    greedy.extend([coin]*number)
optimal = [0] + [target+1]*target
for x in range(1,target+1):
    optimal[x] = min(optimal[x-c]+1 for c in coins if c<=x)
print("탐욕", greedy, "최적 개수", optimal[target])

# %% 3단계 · 반례의 가정 검사
activities = [(0,10),(1,2),(2,3)]
earliest_start = min(activities)
compatible = [(a,b) for a in activities for b in activities if a[1] <= b[0]]
print("가장 빠른 시작", earliest_start, "활동 두 개가 가능한 쌍", compatible)
