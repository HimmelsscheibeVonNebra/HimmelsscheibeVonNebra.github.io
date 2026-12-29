# 15주차 · 모형 구축 절차와 책임 있는 사용: 데이터 누수 실험과 집단별 지표
import random

SEED, N, D, K = 3, 40, 200, 5        # 표본 40개, 아무 뜻 없는 특징 200개, 5-겹
rng = random.Random(SEED)
y = [i % 2 for i in range(N)]        # 정답: 0 과 1 이 반반
rng.shuffle(y)
X = [[rng.randint(0, 1) for _ in range(D)] for _ in range(N)]   # 정답과 무관한 동전 던지기 특징


def agreement(j, idx):               # 특징 j 가 정답과 같은 비율
    return sum(X[i][j] == y[i] for i in idx) / len(idx)


def select(idx):                     # 정답과 가장 잘 맞는(또는 가장 반대인) 특징 하나와 방향을 고른다
    j = max(range(D), key=lambda c: abs(agreement(c, idx) - 0.5))
    return j, agreement(j, idx) >= 0.5


def accuracy(rule, idx):
    j, same = rule
    return sum((X[i][j] == y[i]) == same for i in idx) / len(idx)


folds = [[i for i in range(N) if i % K == k] for k in range(K)]
leaky_rule = select(range(N))        # 잘못: 나누기 전에 전체 자료로 특징을 고른다
print(f"전체 자료로 고른 특징 {leaky_rule[0]}번: 전체에서 정답과 맞는 비율 {accuracy(leaky_rule, range(N)):.3f}")
print("겹  누수 있음(특징 고정)  누수 없음(겹마다 학습 쪽에서 선택)")
leaky, clean = [], []
for k, val in enumerate(folds):
    train = [i for i in range(N) if i % K != k]
    rule = select(train)             # 올바름: 특징 선택도 학습 겹 안에서만 한다
    leaky.append(accuracy(leaky_rule, val))
    clean.append(accuracy(rule, val))
    print(f"{k}        {leaky[-1]:.3f}              {clean[-1]:.3f}  (특징 {rule[0]}번)")
leaky_cv, clean_cv = sum(leaky) / K, sum(clean) / K
print(f"교차검증 정확도: 누수 있음 {leaky_cv:.3f}, 누수 없음 {clean_cv:.3f}  (특징이 정답과 무관하므로 참값은 0.5)")

# 집단별 지표: (집단, 정답, 예측) 의 개수 표
COUNTS = {("가", 1, 1): 8, ("가", 1, 0): 2, ("가", 0, 1): 2, ("가", 0, 0): 8,
          ("나", 1, 1): 4, ("나", 1, 0): 6, ("나", 0, 1): 2, ("나", 0, 0): 8}


def rates(group):
    tp, fn, fp, tn = (sum(v for (g, t, p), v in COUNTS.items() if g in group and (t, p) == key)
                      for key in ((1, 1), (1, 0), (0, 1), (0, 0)))
    total = tp + fn + fp + tn
    return (tp + tn) / total, (tp + fp) / total, tp / (tp + fn), fp / (fp + tn)


print("집단   정확도  양성 예측 비율  TPR(재현율)  FPR")
table = {}
for name, group in (("전체", "가나"), ("가", "가"), ("나", "나")):
    table[name] = rates(group)
    print(f"{name:<4} {table[name][0]:6.2f} {table[name][1]:10.2f} {table[name][2]:12.2f} {table[name][3]:8.2f}")
print(f"TPR 격차 {table['가'][2] - table['나'][2]:.2f}, 양성 예측 비율 격차 {table['가'][1] - table['나'][1]:.2f}")

assert leaky_cv >= 0.65 and abs(clean_cv - 0.5) <= 0.15 and leaky_cv > clean_cv
assert table["전체"][0] == 0.7 and table["가"][2] == 0.8 and table["나"][2] == 0.4
assert table["가"][3] == table["나"][3] == 0.2            # FPR 은 같아도 TPR 은 다를 수 있다
print(f"PASS 누수가 있으면 무의미한 특징으로도 {leaky_cv:.2f}, 바르게 하면 {clean_cv:.2f}; 전체 정확도 0.70 뒤에 TPR 0.80 대 0.40")
