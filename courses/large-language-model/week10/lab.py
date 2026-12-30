# 10주차 · 추론의 효율: KV 캐시, 메모리, 양자화, 추측 디코딩
import math
import random

SEED, D, LAYERS, T = 10, 4, 2, 10          # 모형 너비, 층 수, 토큰 수
BITS = (8, 4, 2)
P = [0.5, 0.3, 0.15, 0.05]                 # 큰 모형(목표)의 다음 토큰 분포
Q = [0.3, 0.4, 0.1, 0.2]                   # 작은 모형(초안)의 분포
GAMMA, ROUNDS = 3, 6000                    # 한 번에 제안하는 토큰 수, 모의실험 횟수
rng = random.Random(SEED)
mults = 0                                  # 스칼라 곱셈 횟수


def dot(a, b):
    global mults
    mults += len(a)
    return sum(x * y for x, y in zip(a, b))


def matrix(rows, cols):
    return [[rng.gauss(0, 0.5) for _ in range(cols)] for _ in range(rows)]


W = [[matrix(D, D) for _ in range(3)] for _ in range(LAYERS)]    # 층마다 W_Q, W_K, W_V (열 단위로 저장)
X = matrix(T, D)                           # 입력 토큰의 벡터


def attend(x, layer, keys, values):        # 새 토큰 하나: k, v 를 붙이고 앞의 모든 k 와 내적한다
    q, k, v = ([dot(x, col) for col in w] for w in W[layer])
    keys.append(k)
    values.append(v)
    s = [dot(q, key) / math.sqrt(D) for key in keys]
    e = [math.exp(a - max(s)) for a in s]
    return [xi + dot([a / sum(e) for a in e], col) for xi, col in zip(x, zip(*values))]   # 잔차 연결


def run(tokens, cache):                    # cache[층] = (키 목록, 값 목록)
    for x in tokens:
        for layer in range(LAYERS):
            x = attend(x, layer, *cache[layer])
    return x


def new_cache():
    return [([], []) for _ in range(LAYERS)]


slow = [run(X[:t], new_cache()) for t in range(1, T + 1)]        # 캐시 없음: 매번 처음부터
no_cache, mults = mults, 0
cache = new_cache()
fast = [run([x], cache) for x in X]                              # 캐시 있음: 새 토큰만
with_cache = mults
gap = max(abs(a - b) for u, v in zip(slow, fast) for a, b in zip(u, v))
formula_no = LAYERS * (3 * D * D * T * (T + 1) // 2 + D * T * (T + 1) * (T + 2) // 3)
formula_yes = LAYERS * (3 * D * D * T + D * T * (T + 1))
stored = sum(len(v) for pair in cache for part in pair for v in part)
print(f"곱셈 수: 캐시 없음 {no_cache} (공식 {formula_no}), 캐시 있음 {with_cache} (공식 {formula_yes}), {no_cache / with_cache:.2f}배")
print(f"출력의 최대 차이 {gap:.1e}, 캐시에 든 수 {stored}개 = 2·L·T·d")
assert gap < 1e-12 and (no_cache, with_cache) == (formula_no, formula_yes) and stored == 2 * LAYERS * T * D

row = [w for mat in W[0] for col in mat for w in col]            # 양자화할 가중치 48개
print("비트   간격 Δ    최대 오차   Δ/2      평균제곱오차  Δ²/12")
for bits in BITS:
    top = 2 ** (bits - 1) - 1                                    # 대칭 양자화: 정수 −top … top
    step = max(abs(w) for w in row) / top
    ints = [round(w / step) for w in row]
    err = [abs(w - i * step) for w, i in zip(row, ints)]
    mse = sum(e * e for e in err) / len(err)
    print(f"{bits:3d} {step:9.5f} {max(err):10.5f} {step / 2:9.5f} {mse:12.2e} {step ** 2 / 12:10.2e}")
    assert max(err) <= step / 2 + 1e-12 and max(map(abs, ints)) == top

alpha = sum(map(min, P, Q))                                      # 초안 토큰을 받아들일 확률
residual = [max(0, a - b) / (1 - alpha) for a, b in zip(P, Q)]   # 거절했을 때 뽑는 분포
output = [b * min(1, a / b) + (1 - alpha) * r for a, b, r in zip(P, Q, residual)]
print(f"수락률 {alpha:.2f}, 잔여 분포 {[round(r, 3) for r in residual]}, 출력 분포 {[round(o, 3) for o in output]}")
assert all(abs(o - a) < 1e-12 for o, a in zip(output, P))
counts = [0] * len(P)
for _ in range(ROUNDS):                                          # 큰 모형 호출 한 번 = 한 라운드
    for _ in range(GAMMA):
        x = rng.choices(range(len(Q)), Q)[0]
        if rng.random() > P[x] / Q[x]:                           # 거절: 잔여 분포에서 뽑고 라운드 끝
            counts[rng.choices(range(len(P)), residual)[0]] += 1
            break
        counts[x] += 1
    else:                                                        # 모두 수락: 목표 분포에서 하나 더
        counts[rng.choices(range(len(P)), P)[0]] += 1
per_call = sum(counts) / ROUNDS
expected = (1 - alpha ** (GAMMA + 1)) / (1 - alpha)
print(f"모의실험 빈도 {[round(c / sum(counts), 3) for c in counts]}, 호출당 토큰 {per_call:.3f} (이론 {expected:.3f})")
assert max(abs(c / sum(counts) - a) for c, a in zip(counts, P)) < 0.02 and abs(per_call - expected) < 0.08
print(f"PASS 캐시는 같은 출력을 {no_cache / with_cache:.2f}배 적은 곱셈으로 내고, 추측 디코딩은 목표 분포를 보존한다")
