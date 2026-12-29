# 1주차 · 벡터와 선형결합
from fractions import Fraction as F
from math import sqrt, acos, degrees

V = (1, 2)
W = (3, 1)
B = (7, 4)                      # c·V + d·W = B 가 되는 c, d 를 찾는다
PARALLEL = (2, 4)               # V 와 평행한 벡터

def add(x, y):
    return tuple(a + b for a, b in zip(x, y))

def scale(c, x):
    return tuple(c * a for a in x)

def dot(x, y):
    return sum(a * b for a, b in zip(x, y))

def norm(x):
    return sqrt(dot(x, x))

def combine(c, v, d, w):
    return add(scale(c, v), scale(d, w))

def coefficients(v, w, b):
    """c·v + d·w = b 를 푼다. v, w 가 평행하면 None."""
    det = v[0] * w[1] - v[1] * w[0]
    if det == 0:
        return None
    return F(b[0] * w[1] - b[1] * w[0], det), F(v[0] * b[1] - v[1] * b[0], det)

print(f"V = {V}, W = {W}")
print("선형결합 c·V + d·W")
print("  c\\d " + "".join(f"{d:>10}" for d in (-1, 0, 1, 2)))
for c in (-1, 0, 1, 2):
    print(f"{c:>5} " + "".join(f"{str(combine(c, V, d, W)):>10}" for d in (-1, 0, 1, 2)))
assert combine(2, V, -1, W) == (-1, 3)

c, d = coefficients(V, W, B)
print(f"{c}·V + {d}·W = {tuple(int(t) for t in combine(c, V, d, W))}  (목표 {B})")
assert (c, d) == (1, 2) and combine(c, V, d, W) == B

cos = dot(V, W) / (norm(V) * norm(W))
angle = degrees(acos(cos))
print(f"V·W = {dot(V, W)}, |V| = {norm(V):.4f}, |W| = {norm(W):.4f}, cos = {cos:.4f}, 각 = {angle:.1f}도")
assert dot(V, W) == 5 and abs(angle - 45) < 1e-9
assert abs(dot(V, W)) <= norm(V) * norm(W)              # 코시–슈바르츠 부등식
assert norm(add(V, W)) <= norm(V) + norm(W)             # 삼각 부등식
print(f"|V+W| = {norm(add(V, W)):.4f} <= |V|+|W| = {norm(V) + norm(W):.4f}")

print(f"평행한 두 벡터 {V}, {PARALLEL} 로 {B} 만들기: {coefficients(V, PARALLEL, B)}")
assert coefficients(V, PARALLEL, B) is None             # 결합이 직선 하나만 채운다
assert dot((2, -1), V) == 0                             # (2,-1) 은 V 와 수직
print("PASS 2V-W=(-1,3), 1·V+2·W=(7,4), V·W=5, 각 45도, 평행하면 해 없음")
