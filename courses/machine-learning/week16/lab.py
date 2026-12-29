# 16주차 · 종합: 분할 -> 표준화 -> 교차검증으로 모형 선택 -> 시험 집합 한 번 평가
import math
import random

SEED, N, K = 6, 60, 5
rng = random.Random(SEED)
data = []
for i in range(N):                   # 두 특징의 단위가 크게 다르다: 첫째는 1 안팎, 둘째는 3000 안팎
    c = i % 2
    data.append(((rng.gauss(2.0 * c, 1.0), rng.gauss(50 * c, 100.0) + 3000), c))
rng.shuffle(data)
train, test = data[:45], data[45:]


def scaler(rows):                    # 평균과 표준편차는 넘겨받은 자료(학습 쪽)에서만 구한다
    cols = list(zip(*(x for x, _ in rows)))
    mu = [sum(c) / len(c) for c in cols]
    sd = [math.sqrt(sum((v - m) ** 2 for v in c) / len(c)) for c, m in zip(cols, mu)]
    return lambda x: tuple((v - m) / s for v, m, s in zip(x, mu, sd))


def fit_majority(rows):
    major = round(sum(y for _, y in rows) / len(rows))
    return lambda x: major


def fit_knn(k):
    def fit(rows):
        def predict(x):
            near = sorted(rows, key=lambda r: math.dist(r[0], x))[:k]
            return round(sum(y for _, y in near) / k)
        return predict
    return fit


def fit_logistic(rows, eta=0.5, steps=300):
    w, b, n = [0.0, 0.0], 0.0, len(rows)
    for _ in range(steps):
        d = [1 / (1 + math.exp(-(w[0] * x[0] + w[1] * x[1] + b))) - y for x, y in rows]
        w = [w[j] - eta * sum(di * x[j] for di, (x, _) in zip(d, rows)) / n for j in (0, 1)]
        b -= eta * sum(d) / n
    return lambda x: 1 if w[0] * x[0] + w[1] * x[1] + b >= 0 else 0


def evaluate(fit, fit_rows, eval_rows, scale=True):
    s = scaler(fit_rows) if scale else (lambda x: x)
    model = fit([(s(x), y) for x, y in fit_rows])
    return sum(model(s(x)) == y for x, y in eval_rows) / len(eval_rows)


def cross_validate(fit, rows, scale=True):
    accs = []
    for k in range(K):
        val = [r for i, r in enumerate(rows) if i % K == k]
        tr = [r for i, r in enumerate(rows) if i % K != k]
        accs.append(evaluate(fit, tr, val, scale))        # 표준화도 겹마다 학습 쪽에서 다시 구한다
    return accs


CANDIDATES = {"다수결 기준선": fit_majority, "kNN k=1": fit_knn(1), "kNN k=5": fit_knn(5), "로지스틱 회귀": fit_logistic}
print(f"학습 {len(train)}개 / 시험 {len(test)}개, 학습 집합의 양성 비율 {sum(y for _, y in train) / len(train):.3f}")
print("모형            겹별 정확도                      평균")
cv = {}
for name, fit in CANDIDATES.items():
    accs = cross_validate(fit, train)
    cv[name] = sum(accs) / K
    print(f"{name:<12} " + " ".join(f"{a:.3f}" for a in accs) + f"   {cv[name]:.3f}")
raw = sum(cross_validate(fit_knn(5), train, scale=False)) / K
print(f"표준화 없이 kNN k=5: {raw:.3f}  (거리를 큰 단위의 특징이 지배한다)")

best = max(cv, key=cv.get)
test_acc = evaluate(CANDIDATES[best], train, test)        # 고른 모형을 학습 전체로 다시 맞추고 시험은 한 번만
print(f"선택: {best} (교차검증 {cv[best]:.3f}) -> 시험 정확도 {test_acc:.3f}")

assert len(train) + len(test) == N and not (set(train) & set(test))
assert cv[best] > cv["다수결 기준선"] + 0.15 and cv["kNN k=5"] > raw
assert test_acc >= 0.7
print(f"PASS 기준선 {cv['다수결 기준선']:.3f} < {best} {cv[best]:.3f}, 시험 정확도 {test_acc:.3f}")
