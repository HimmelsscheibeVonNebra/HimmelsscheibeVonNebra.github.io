# 1주차 · 학습/검증/시험 분할과 일반화: 평균, 외우기, 직선 세 모형을 비교한다
import random

SEED, N, NOISE = 7, 30, 1.0          # 값을 바꿔 다시 실행해 본다
TRUE_W, TRUE_B = 2.0, 1.0            # 데이터를 만든 규칙 y = 2x + 1 + 잡음

rng = random.Random(SEED)
xs = [v / 10 for v in rng.sample(range(100), N)]          # 겹치지 않는 x 30개 (0.0 ~ 9.9)
data = [(x, round(TRUE_W * x + TRUE_B + rng.gauss(0, NOISE), 2)) for x in xs]
rng.shuffle(data)
train, val, test = data[:18], data[18:24], data[24:]      # 60% / 20% / 20%


def fit_mean(rows):                  # 기준선: 입력을 보지 않고 평균만 답한다
    m = sum(y for _, y in rows) / len(rows)
    return lambda x: m


def fit_memorize(rows):              # 외우기: 가장 가까운 학습 예제의 답을 그대로 돌려준다
    return lambda x: min(rows, key=lambda r: abs(r[0] - x))[1]


def fit_line(rows):                  # 직선: 최소제곱 w = Sxy / Sxx, b = ȳ − w·x̄
    n = len(rows)
    mx, my = sum(x for x, _ in rows) / n, sum(y for _, y in rows) / n
    w = sum((x - mx) * (y - my) for x, y in rows) / sum((x - mx) ** 2 for x, _ in rows)
    return lambda x: w * x + (my - w * mx)


def mse(model, rows):
    return sum((model(x) - y) ** 2 for x, y in rows) / len(rows)


print(f"분할: 학습 {len(train)}개, 검증 {len(val)}개, 시험 {len(test)}개")
print("모형      학습 MSE   검증 MSE")
scores = {}
for name, fit in (("평균", fit_mean), ("외우기", fit_memorize), ("직선", fit_line)):
    model = fit(train)               # 학습 집합만 보고 만든다
    scores[name] = (mse(model, train), mse(model, val), model)
    print(f"{name:<6} {scores[name][0]:9.3f} {scores[name][1]:10.3f}")

best = min(scores, key=lambda k: scores[k][1])            # 검증 오차로 모형을 고른다
test_mse = mse(scores[best][2], test)                     # 시험 집합은 마지막에 한 번만 쓴다
print(f"검증 오차가 가장 작은 모형: {best} -> 시험 MSE {test_mse:.3f}")
gap = scores["외우기"][1] - scores["외우기"][0]
print(f"외우기 모형의 일반화 격차(검증 − 학습): {gap:.3f}")

assert not (set(train) & set(test)) and not (set(train) & set(val))
assert scores["외우기"][0] == 0.0                         # 학습 오차 0 이 좋은 모형을 뜻하지 않는다
assert best == "직선" and scores["직선"][1] < scores["외우기"][1] < scores["평균"][1]
print(f"PASS 학습 오차 0인 외우기보다 직선이 검증에서 낫다: 시험 MSE {test_mse:.3f}")
