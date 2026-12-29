# 15주차 실습: 가중치를 int8 격자로 옮기는 양자화의 오차·저장량, 그리고 행렬 곱의 연산 수
import math
import struct

WEIGHTS = [0.82, -0.41, 0.05, -1.27, 0.33, 1.9]     # float 가중치
CLIP_RANGES = [1.27, 1.9]                           # 표현할 최대 절댓값 후보 (범위를 어디까지 잡을까)
PARAMS = 1_000_000                                  # 저장량 계산에 쓸 가중치 개수
POINTS = [(1.0, 2.0), (2.0, 0.5), (-1.0, 1.0), (2.0, 2.05), (3.0, -1.0)]
MODEL_W, MODEL_B = [0.6, -0.58], -0.01              # 작은 선형 분류기: w·x + b > 0 이면 1

def quantize(values, max_abs):
    """대칭 int8 양자화: 간격 = max_abs/127, 반올림 후 [-127, 127] 로 자른다."""
    scale = max_abs / 127
    q = [max(-127, min(127, math.floor(v / scale + 0.5))) for v in values]
    return q, scale

def dequantize(q, scale):
    return [v * scale for v in q]

def matmul_count(a_rows, inner, b_cols):
    """(a_rows×inner)·(inner×b_cols) 행렬 곱의 (곱셈 수, 덧셈 수)"""
    outputs = a_rows * b_cols
    return outputs * inner, outputs * (inner - 1)

print("[1] 범위에 따른 양자화 오차")
worst = {}
for max_abs in CLIP_RANGES:
    q, scale = quantize(WEIGHTS, max_abs)
    restored = dequantize(q, scale)
    errors = [abs(a - b) for a, b in zip(WEIGHTS, restored)]
    worst[max_abs] = max(errors)
    print(f"  범위 ±{max_abs}: 간격 {scale:.5f}")
    print("    정수   ", q)
    print("    복원   ", [round(v, 3) for v in restored])
    print(f"    최대 오차 {max(errors):.4f} (간격의 절반 {scale / 2:.4f})")

float_bytes, int_bytes = struct.calcsize("f"), struct.calcsize("b")
print(f"[2] 가중치 {PARAMS:,}개의 저장량: float32 {PARAMS * float_bytes:,}바이트, int8 {PARAMS * int_bytes:,}바이트")

print("[3] 양자화 전후의 분류 결과")
q, scale = quantize(MODEL_W + [MODEL_B], max(abs(v) for v in MODEL_W))
qw, qb = dequantize(q, scale)[:2], dequantize(q, scale)[2]
classify = lambda w, b, p: int(w[0] * p[0] + w[1] * p[1] + b > 0)
same = 0
for p in POINTS:
    before, after = classify(MODEL_W, MODEL_B, p), classify(qw, qb, p)
    same += before == after
    score = MODEL_W[0] * p[0] + MODEL_W[1] * p[1] + MODEL_B
    q_score = qw[0] * p[0] + qw[1] * p[1] + qb
    print(f"  {p}: 점수 {score:+.4f} → {before} | 양자화 뒤 점수 {q_score:+.4f} → {after}")
print(f"  일치 {same}/{len(POINTS)}")

mults, adds = matmul_count(2, 3, 2)
print(f"[4] 2×3 · 3×2 행렬 곱: 출력 4칸, 곱셈 {mults}번, 덧셈 {adds}번 (칸마다 독립적으로 계산 가능)")

largest = max(abs(v) for v in WEIGHTS)
assert all(worst[r] <= r / 127 / 2 + 1e-12 for r in CLIP_RANGES if r >= largest)   # 범위 안이면 오차 ≤ 간격/2
assert all(abs(worst[r] - (largest - r)) < 1e-9 for r in CLIP_RANGES if r < largest - r / 127)   # 잘린 만큼이 오차
assert quantize([0.82, -0.41, 0.05, -1.27, 0.33, 1.9], 1.27)[0] == [82, -41, 5, -127, 33, 127]
assert PARAMS * float_bytes == 4 * PARAMS * int_bytes and (mults, adds) == (12, 8)
assert matmul_count(1000, 1000, 1000)[0] == 10 ** 9
print(f"PASS int8 양자화의 오차 한계·클리핑, 저장량 4배 차이, 분류 일치 {same}/{len(POINTS)} 확인")
