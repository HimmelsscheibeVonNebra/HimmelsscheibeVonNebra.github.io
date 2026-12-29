# 16주차 실습: 9~15주 모의 계산을 한 번에 검산하고, 전반부(1~7주)와의 연결 고리를 값으로 확인한다
import math

LEARNING_RATE = 0.1
X, Y = 2.0, 4.0                    # 한 샘플 (정답 관계는 y = 2x)
SCORES, MASK = [1.0, 1.0, 5.0], [1, 1, 0]      # 어텐션 점수와 마스크(0 = 볼 수 없음)
LOGITS = [math.log(4), 0.0]        # 두 후보의 logit
STEP = 0.1                         # 양자화 간격

def gd_steps(w, steps):
    """모델 ŷ = w·x, 손실 (ŷ − y)². 걸음마다 (w, 손실, 기울기)를 기록한다."""
    log = []
    for _ in range(steps):
        error = w * X - Y
        grad = 2 * error * X
        log.append((w, error ** 2, grad))
        w -= LEARNING_RATE * grad
    return w, log

def perceptron(w1, w2, b, x1, x2):
    return int(w1 * x1 + w2 * x2 + b > 0)

def conv_valid(image, kernel):
    k, n = len(kernel), len(image) - len(kernel) + 1
    return [[sum(image[r + i][c + j] * kernel[i][j] for i in range(k) for j in range(k))
             for c in range(n)] for r in range(n)]

def masked_softmax(scores, mask):
    kept = [s if m else -math.inf for s, m in zip(scores, mask)]   # softmax 전에 가린다
    exps = [math.exp(s - max(kept)) for s in kept]
    return [e / sum(exps) for e in exps]

def softmax_t(logits, t):
    exps = [math.exp(v / t) for v in logits]
    return [e / sum(exps) for e in exps]

print("[9주] 경사하강법 두 걸음 (w=0 에서 시작)")
w, log = gd_steps(0.0, 2)
for i, (wi, loss, grad) in enumerate(log, start=1):
    print(f"  걸음 {i}: w={wi:.2f}, 손실 {loss:.2f}, 기울기 {grad:.1f} → 새 w={wi - LEARNING_RATE * grad:.2f}")

pairs = [(0, 0), (0, 1), (1, 0), (1, 1)]
and_out = [perceptron(1, 1, -1.5, *p) for p in pairs]
xor_out = [max(0, a + b) - 2 * max(0, a + b - 1) for a, b in pairs]
print("[10주] 퍼셉트론 AND", and_out, "| 게이트 AND", [a & b for a, b in pairs], "| 은닉층 XOR", xor_out)

feature = conv_valid([[1, 2, 0], [0, 1, 3], [4, 0, 1]], [[1, 0], [0, -1]])
print("[11주] 3×3 이미지에 2×2 필터 [[1,0],[0,-1]] →", feature)

h = 0.0
for x in [1, 0, 0]:
    h = 0.5 * h + x
print("[12주] h ← 0.5·h + x, 입력 [1, 0, 0] 의 마지막 상태", h)

attn = masked_softmax(SCORES, MASK)
print("[13주] 점수", SCORES, "에 마스크", MASK, "→ 가중치", [round(a, 3) for a in attn])

raw = "가".encode("utf-8")
p1, p2 = softmax_t(LOGITS, 1.0), softmax_t(LOGITS, 2.0)
print("[14주] '가' 의 UTF-8 바이트", [f"{b:02X}" for b in raw], "→ 바이트 단위 토큰", len(raw), "개")
print(f"       T=1 확률 {[round(p, 3) for p in p1]}, T=2 확률 {[round(p, 3) for p in p2]}")

value = 0.26
level = math.floor(value / STEP + 0.5)
print(f"[15주] {value} 를 간격 {STEP} 격자로: 정수 {level}, 복원 {level * STEP:.1f}, 오차 {abs(value - level * STEP):.2f}")
print(f"       가중치 100만 개: 32비트면 {10**6 * 32 // 8:,}바이트, 8비트면 {10**6 * 8 // 8:,}바이트")

assert [round(v, 6) for v in log[0]] == [0.0, 16.0, -16.0]
assert LEARNING_RATE != 0.1 or (abs(log[1][0] - 1.6) < 1e-12 and abs(w - 1.92) < 1e-12)
assert and_out == [a & b for a, b in pairs] and xor_out == [a ^ b for a, b in pairs]
assert feature == [[0, -1], [0, 0]] and h == 0.25
assert attn == [0.5, 0.5, 0.0] and list(raw) == [0xEA, 0xB0, 0x80]
assert abs(p1[0] - 0.8) < 1e-12 and abs(p2[0] - 2 / 3) < 1e-12 and level == 3
print("PASS 9~15주 모의 계산 7건과 전반부 연결(게이트·인코딩·수 표현) 검산 완료")
