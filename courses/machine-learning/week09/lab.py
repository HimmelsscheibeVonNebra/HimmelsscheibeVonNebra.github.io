# 9주차 · 앙상블: 결정 그루터기(stump)로 하는 AdaBoost 와 배깅의 부트스트랩 표본
import math
import random

X = list(range(10))
Y = [1, 1, 1, -1, -1, -1, 1, 1, 1, -1]
ROUNDS = 3
n = len(X)
STUMPS = [(t + 0.5, s) for t in range(-1, n) for s in (1, -1)]   # (경계, 부호): x < 경계 이면 부호, 아니면 −부호


def stump(x, th, sign):
    return sign if x < th else -sign


def best_stump(weights):             # 가중 오류 ε = Σ w_i·[h(x_i) ≠ y_i] 가 가장 작은 그루터기
    def err(h):
        return sum(w for x, y, w in zip(X, Y, weights) if stump(x, *h) != y)
    h = min(STUMPS, key=err)
    return h, err(h)


def vote(model, x):                  # H(x) = sign( Σ α_t·h_t(x) )
    return 1 if sum(a * stump(x, *h) for a, h in model) >= 0 else -1


w = [1 / n] * n
model = []
print("회  그루터기          ε       α     틀린 x     앙상블의 학습 오류")
for t in range(1, ROUNDS + 1):
    h, eps = best_stump(w)
    alpha = 0.5 * math.log((1 - eps) / eps)               # α = ½·ln((1−ε)/ε)
    wrong = [x for x, y in zip(X, Y) if stump(x, *h) != y]
    w = [wi * math.exp(-alpha * y * stump(x, *h)) for x, y, wi in zip(X, Y, w)]
    z = sum(w)                                            # 정규화 상수 Z = 2·√(ε(1−ε))
    assert abs(z - 2 * math.sqrt(eps * (1 - eps))) < 1e-12
    w = [wi / z for wi in w]
    model.append((alpha, h))
    train_err = sum(vote(model, x) != y for x, y in zip(X, Y)) / n
    print(f"{t}   x<{h[0]:<4} 이면 {h[1]:+d}  {eps:.4f}  {alpha:.4f}  {str(wrong):<10} {train_err:.1f}")
    print("    새 가중치: " + " ".join(f"{wi:.3f}" for wi in w))
    assert abs(sum(wi for x, y, wi in zip(X, Y, w) if stump(x, *h) != y) - 0.5) < 1e-12   # 방금 쓴 그루터기는 새 가중치로 오류 1/2

# 배깅: 복원 추출한 표본마다 그루터기를 하나씩 학습해 다수결한다
rng = random.Random(3)
B, uniq, bag = 25, [], []
for _ in range(B):
    idx = [rng.randrange(n) for _ in range(n)]
    uniq.append(len(set(idx)) / n)
    counts = [idx.count(i) / n for i in range(n)]         # 표본에 뽑힌 횟수를 가중치로 쓴다
    bag.append(best_stump(counts)[0])
bag_acc = sum((1 if sum(stump(x, *h) for h in bag) >= 0 else -1) == y for x, y in zip(X, Y)) / n
print(f"부트스트랩 {B}개: 서로 다른 자료의 비율 평균 {sum(uniq) / B:.3f} (이론값 1−(1−1/n)^n = {1 - (1 - 1 / n) ** n:.3f})")
print(f"그루터기 하나 {1 - best_stump([1 / n] * n)[1]:.1f}, 배깅 {B}개 다수결 {bag_acc:.1f}, AdaBoost {ROUNDS}회 {1 - train_err:.1f}")

eps_list = [round(0.5 * (1 - math.tanh(a)), 4) for a, _ in model]   # α 에서 ε 을 되돌린다
assert [round(a, 4) for a, _ in model] == [0.4236, 0.6496, 0.7520] and eps_list == [0.3, 0.2143, 0.1818]
assert train_err == 0.0
print("PASS 그루터기 하나는 정확도 0.7 이지만 AdaBoost 3회의 가중 다수결은 10개를 모두 맞힌다")
