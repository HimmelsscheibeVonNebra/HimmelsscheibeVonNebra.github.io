# 13주차 · 가십으로 퍼지는 소식의 라운드 수, 그리고 G-카운터·PN-카운터의 병합 법칙
from itertools import permutations
from random import Random

N, SEED, FANOUT = 64, 5, 1       # 노드 수, 난수 시드, 한 라운드에 고르는 상대 수

# 1) 푸시 가십: 소식을 아는 노드가 라운드마다 무작위 상대 FANOUT 명에게 전한다
def gossip_rounds(n, seed, fanout):
    rng, informed, history = Random(seed), {0}, [1]
    while len(informed) < n:
        for node in sorted(informed):
            for peer in rng.sample([x for x in range(n) if x != node], fanout):
                informed = informed | {peer}             # 이번 라운드에 새로 안 노드는 다음 라운드부터 전한다
        history.append(len(informed))
    return history

history = gossip_rounds(N, SEED, FANOUT)
print(f"노드 {N}대, 한 라운드에 {FANOUT}명에게 전달 (시드 {SEED})")
for r, count in enumerate(history):
    print(f"  라운드 {r:>2}: {count:>3}대 {'#' * (count // 2)}")
rounds = [len(gossip_rounds(N, seed, FANOUT)) - 1 for seed in range(50)]
print(f"시드 50개의 라운드 수: 최소 {min(rounds)}, 평균 {sum(rounds) / 50:.1f}, 최대 {max(rounds)}  (log2 {N} = {N.bit_length() - 1})")

# 2) G-카운터: 복제본마다 자기 칸만 올리고, 병합은 칸별 최댓값
def merge(a, b):
    return tuple(max(x, y) for x, y in zip(a, b))
def increment(counter, replica, amount=1):
    return counter[:replica] + (counter[replica] + amount,) + counter[replica + 1:]

zero = (0, 0, 0)
a = increment(increment(zero, 0), 0)                     # 복제본 0 에서 2번
b = increment(zero, 1, 3)                                # 복제본 1 에서 3번
c = increment(zero, 2)                                   # 복제본 2 에서 1번
print("\nG-카운터 a, b, c =", a, b, c)
merged = {merge(merge(x, y), z) for x, y, z in permutations([a, b, c])}
print("여섯 가지 병합 순서의 결과:", merged, "값", sum(next(iter(merged))))
again = merge(merge(a, b), b)
print("b 를 한 번 더 병합:", again, "값", sum(again), "/ 정수를 그냥 더하는 병합이면", sum(a) + sum(b) + sum(b))

# 3) PN-카운터: 증가용 P 와 감소용 N 두 G-카운터. 값은 sum(P) - sum(N)
def pn_merge(x, y):
    return (merge(x[0], y[0]), merge(x[1], y[1]))
def pn_value(x):
    return sum(x[0]) - sum(x[1])
p0 = (increment(zero, 0, 5), zero)                       # 복제본 0: +5
p1 = (zero, increment(zero, 1, 2))                       # 복제본 1: -2
p2 = (increment(zero, 2, 1), increment(zero, 2, 3))      # 복제본 2: +1, -3
pn = pn_merge(pn_merge(p0, p1), p2)
print("PN-카운터 병합:", pn, "값", pn_value(pn))

states = [a, b, c, merge(a, b), zero]
assert all(merge(x, y) == merge(y, x) for x in states for y in states)                       # 교환 법칙
assert all(merge(merge(x, y), z) == merge(x, merge(y, z)) for x in states for y in states for z in states)   # 결합 법칙
assert all(merge(x, x) == x for x in states)                                                 # 멱등 법칙
assert merged == {(2, 3, 1)} and sum(again) == 5 and pn_value(pn) == 1
assert pn_merge(p2, pn_merge(p1, p0)) == pn and history[-1] == N and max(rounds) <= 4 * (N.bit_length() - 1)
print(f"PASS 소식은 {len(history) - 1}라운드에 {N}대 모두에 퍼지고, 카운터는 병합 순서와 중복에 상관없이 6과 1로 수렴한다")
