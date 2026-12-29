# 6주차 · k-최근접 이웃과 차원의 저주
import math
import random

POINTS = [((1.0, 1.0), "A"), ((1.5, 2.0), "A"), ((2.0, 1.5), "A"), ((2.5, 2.5), "A"), ((3.0, 1.0), "A"),
          ((4.5, 3.5), "A"),                                # B 무리 안에 섞인 A (잡음)
          ((4.0, 4.0), "B"), ((5.0, 4.5), "B"), ((4.5, 5.0), "B"), ((5.5, 3.5), "B"), ((3.5, 4.5), "B"),
          ((2.0, 2.5), "B")]                                # A 무리 안에 섞인 B (잡음)
QUERY = (4.5, 3.8)
KS = (1, 3, 5, 7)


def dist(p, q):                      # 유클리드 거리
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(p, q)))


def knn(train, q, k):
    near = sorted(train, key=lambda r: dist(r[0], q))[:k]
    votes = {}
    for _, label in near:
        votes[label] = votes.get(label, 0) + 1
    return max(sorted(votes), key=lambda c: votes[c]), near


print(f"질의점 {QUERY} 에서 가까운 순서:")
for (p, label) in sorted(POINTS, key=lambda r: dist(r[0], QUERY))[:5]:
    print(f"  {p} {label}  거리 {dist(p, QUERY):.3f}")

print(" k  질의 예측  하나 빼기(LOO) 정확도")
loo, answer = {}, {}
for k in KS:
    answer[k], _ = knn(POINTS, QUERY, k)
    hits = sum(knn(POINTS[:i] + POINTS[i + 1:], p, k)[0] == label for i, (p, label) in enumerate(POINTS))
    loo[k] = hits / len(POINTS)
    print(f"{k:2d}     {answer[k]}        {hits}/{len(POINTS)} = {loo[k]:.3f}")

# 차원의 저주: 차원이 커지면 가장 가까운 점과 가장 먼 점의 거리가 비슷해진다
rng = random.Random(1)
ratios = []
print("차원 d   최근접 거리  최원 거리   비율(최근접/최원)")
for d in (1, 2, 10, 100, 1000):
    q = [rng.random() for _ in range(d)]
    ds = [dist(q, [rng.random() for _ in range(d)]) for _ in range(100)]
    ratios.append(min(ds) / max(ds))
    print(f"{d:6d} {min(ds):11.3f} {max(ds):10.3f} {ratios[-1]:12.3f}")
print(f"단위 초입방체의 한 변 0.5 인 정육면체가 차지하는 부피: d=2 -> {0.5 ** 2}, d=10 -> {0.5 ** 10:.6f}")

assert answer[1] == "A" and answer[3] == "B"              # k=1 은 잡음 점 하나에 끌려간다
assert loo[1] < loo[3]
assert ratios == sorted(ratios) and ratios[-1] > 0.9
print(f"PASS k=1 -> {answer[1]}, k=3 -> {answer[3]}, LOO 정확도 {loo[1]:.3f} -> {loo[3]:.3f}, d=1000 거리 비율 {ratios[-1]:.2f}")
