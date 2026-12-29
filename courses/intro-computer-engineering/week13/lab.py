# 13주차 실습: 스케일드 닷프로덕트 어텐션과 인과 마스크를 표준 라이브러리로 계산한다
import math

TOKENS = ["나는", "사과를", "먹었다"]
X = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]      # 토큰 벡터 (이 실습에서는 Q = K = V = X)

def softmax(scores):
    m = max(scores)                            # 큰 값을 먼저 빼 두면 지수 계산이 안정적이다
    exps = [math.exp(s - m) for s in scores]
    return [e / sum(exps) for e in exps]

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def attention(Q, K, V, causal=False):
    """행마다: 점수 = q·k / √d_k → (마스크) → softmax → V의 가중합"""
    d_k = len(K[0])
    weights, outputs = [], []
    for i, q in enumerate(Q):
        scores = [dot(q, k) / math.sqrt(d_k) for k in K]
        if causal:                             # 미래 위치의 점수를 softmax 전에 -inf 로 만든다
            scores = [s if j <= i else -math.inf for j, s in enumerate(scores)]
        w = softmax(scores)
        weights.append(w)
        outputs.append([sum(wj * v[c] for wj, v in zip(w, V)) for c in range(len(V[0]))])
    return weights, outputs

def show(weights, outputs):
    for token, w, out in zip(TOKENS, weights, outputs):
        print(f"  {token:<4} 가중치 {[round(x, 3) for x in w]} → 출력 {[round(x, 3) for x in out]}")

print("[1] 손계산 예: 점수 [ln 3, 0] → 가중치 → V의 가중합")
w = softmax([math.log(3), 0.0])
mixed = [w[0] * 4 + w[1] * 0, w[0] * 0 + w[1] * 8]
print(f"  가중치 {[round(x, 2) for x in w]}, V=[[4,0],[0,8]] 의 가중합 {[round(x, 2) for x in mixed]}")

print("[2] 셀프 어텐션 (마스크 없음)")
weights, outputs = attention(X, X, X)
show(weights, outputs)

print("[3] 인과 마스크: 각 위치는 자기와 그 앞만 본다")
masked_w, masked_out = attention(X, X, X, causal=True)
show(masked_w, masked_out)

changed = [X[0], X[1], [5.0, -3.0]]            # 마지막 토큰만 바꿔 본다
_, changed_out = attention(changed, changed, changed, causal=True)
print("[4] 마지막 토큰을 바꾼 뒤 앞 두 위치의 출력:", [[round(x, 3) for x in o] for o in changed_out[:2]])

assert all(abs(a - b) < 1e-12 for a, b in zip(w, [0.75, 0.25])) and all(abs(a - b) < 1e-12 for a, b in zip(mixed, [3, 2]))
assert all(abs(sum(row) - 1) < 1e-12 for row in weights + masked_w)
assert all(masked_w[i][j] == 0 for i in range(3) for j in range(3) if j > i)
assert masked_w[0] == [1.0, 0.0, 0.0] and masked_out[0] == X[0]
assert changed_out[:2] == masked_out[:2]       # 미래를 바꿔도 과거 위치의 출력은 그대로다
assert weights[2].index(max(weights[2])) == 2
print("PASS 어텐션 가중치의 행 합 1, 손계산 [0.75, 0.25], 인과 마스크의 정보 차단 확인")
