# 5주차 · 평가 지표와 교차검증: 혼동 행렬, ROC/AUC, k-겹 교차검증
SCORES = [0.95, 0.85, 0.80, 0.70, 0.55, 0.45, 0.40, 0.30, 0.20, 0.10]   # 모형이 준 양성 점수
LABELS = [1, 1, 0, 1, 1, 0, 1, 0, 0, 0]                                 # 실제 정답
THRESHOLD, K = 0.5, 5


def confusion(scores, labels, th):
    tp = sum(s >= th and y == 1 for s, y in zip(scores, labels))
    fp = sum(s >= th and y == 0 for s, y in zip(scores, labels))
    fn = sum(s < th and y == 1 for s, y in zip(scores, labels))
    tn = sum(s < th and y == 0 for s, y in zip(scores, labels))
    return tp, fp, fn, tn


tp, fp, fn, tn = confusion(SCORES, LABELS, THRESHOLD)
precision, recall = tp / (tp + fp), tp / (tp + fn)
f1 = 2 * precision * recall / (precision + recall)
accuracy = (tp + tn) / len(LABELS)
print(f"임계값 {THRESHOLD}: TP={tp} FP={fp} FN={fn} TN={tn}")
print(f"정확도 {accuracy:.2f}  정밀도 {precision:.2f}  재현율 {recall:.2f}  F1 {f1:.2f}")

# ROC: 임계값을 높은 점수부터 내려 가며 (FPR, TPR) 점을 찍는다
P, N = sum(LABELS), len(LABELS) - sum(LABELS)
roc = [(0.0, 0.0)]
print("임계값   FPR   TPR")
for th in sorted(set(SCORES), reverse=True):
    a, b, _, _ = confusion(SCORES, LABELS, th)
    roc.append((b / N, a / P))
    print(f"  {th:.2f}  {b / N:.1f}   {a / P:.1f}")
auc = sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(roc, roc[1:]))   # 사다리꼴 넓이

# AUC 의 다른 뜻: 양성 하나와 음성 하나를 뽑았을 때 양성의 점수가 더 높을 비율
pos = [s for s, y in zip(SCORES, LABELS) if y == 1]
neg = [s for s, y in zip(SCORES, LABELS) if y == 0]
wins = sum((p > q) + 0.5 * (p == q) for p in pos for q in neg)
print(f"AUC(사다리꼴) = {auc:.2f},  순서가 맞는 쌍 {wins:.0f}/{P * N} = {wins / (P * N):.2f}")


# k-겹 교차검증: 학습 겹에서 임계값(두 클래스 평균 점수의 중간)을 정하고 남은 겹에서 평가한다
def learn_threshold(idx):
    m1 = [SCORES[i] for i in idx if LABELS[i] == 1]
    m0 = [SCORES[i] for i in idx if LABELS[i] == 0]
    return (sum(m1) / len(m1) + sum(m0) / len(m0)) / 2


fold_acc = []
print("겹  검증 번호   학습한 임계값  검증 정확도")
for k in range(K):
    val_idx = [i for i in range(len(SCORES)) if i % K == k]
    train_idx = [i for i in range(len(SCORES)) if i % K != k]
    th = learn_threshold(train_idx)
    acc = sum((SCORES[i] >= th) == (LABELS[i] == 1) for i in val_idx) / len(val_idx)
    fold_acc.append(acc)
    print(f"{k}   {val_idx}      {th:.4f}        {acc:.1f}")
cv = sum(fold_acc) / K
print(f"{K}-겹 교차검증 정확도 = {cv:.2f}")

assert (tp, fp, fn, tn) == (4, 1, 1, 4)
assert abs(precision - 0.8) < 1e-12 and abs(recall - 0.8) < 1e-12 and abs(f1 - 0.8) < 1e-12
assert abs(auc - 0.84) < 1e-12 and abs(wins / (P * N) - auc) < 1e-12
assert sorted(i for k in range(K) for i in range(len(SCORES)) if i % K == k) == list(range(10))
print(f"PASS 정밀도·재현율 {precision:.1f}, AUC {auc:.2f}, {K}-겹 교차검증 정확도 {cv:.2f}")
