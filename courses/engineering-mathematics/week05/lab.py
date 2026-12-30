# 5주차 · 연립 미분방정식과 위상 평면
import cmath

CASES = [                                   # (이름, 행렬 A): x' = Ax
    ("식는 두 물체", [[-2, 1], [1, -2]]),
    ("서로 키우는 두 양", [[1, 2], [2, 1]]),
    ("감쇠 진동 m=1 c=2 k=5", [[0, 1], [-5, -2]]),
    ("무감쇠 진동 m=1 k=4", [[0, 1], [-4, 0]]),
]
A = [[0, 1], [-5, -2]]                      # 궤적을 따라갈 행렬
X0 = (1.0, 0.0)                             # 초깃값 (x, v)
TIMES = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0]

def eigen(M):
    (a, b), (c, d) = M
    T, D = a + d, a * d - b * c             # 대각합과 행렬식
    root = cmath.sqrt(T * T - 4 * D)
    return T, D, ((T + root) / 2, (T - root) / 2)

def classify(M):
    T, D, _ = eigen(M)
    disc = T * T - 4 * D
    if D < 0:
        return "안장점"
    if D == 0:
        return "고립되지 않은 평형점"
    if disc < 0:
        return "중심" if T == 0 else ("안정 나선" if T < 0 else "불안정 나선")
    return "안정 마디" if T < 0 else "불안정 마디"

def eigvec(M, lam):                         # (A - lam I) v = 0 의 해 하나
    (a, b), (c, d) = M
    return (b, lam - a) if b != 0 else (lam - d, c) if c != 0 else ((1, 0) if lam == a else (0, 1))

def solver(M, x0):                          # x(t) = c1 v1 e^(l1 t) + c2 v2 e^(l2 t)
    _, _, (l1, l2) = eigen(M)
    assert abs(l1 - l2) > 1e-12, "고윳값이 중복이면 이 공식으로 풀 수 없다"
    v1, v2 = eigvec(M, l1), eigvec(M, l2)
    det = v1[0] * v2[1] - v2[0] * v1[1]
    c1 = (x0[0] * v2[1] - v2[0] * x0[1]) / det          # 크라머 공식
    c2 = (v1[0] * x0[1] - x0[0] * v1[1]) / det
    return lambda t: tuple((c1 * v1[i] * cmath.exp(l1 * t) + c2 * v2[i] * cmath.exp(l2 * t)).real for i in (0, 1))

fmt = lambda z: f"{z.real:.4g}" if abs(z.imag) < 1e-12 else f"{z.real:.4g}{z.imag:+.4g}i"
print("이름                    대각합 행렬식  고윳값            분류")
kinds = []
for name, M in CASES:
    T, D, (l1, l2) = eigen(M)
    kinds.append(classify(M))
    print(f"{name:<{24 - sum(ord(ch) > 127 for ch in name)}}{T:>4} {D:>6}   {fmt(l1) + ', ' + fmt(l2):<17} {kinds[-1]}")
assert kinds == ["안정 마디", "안장점", "안정 나선", "중심"]

x = solver(A, X0)
print(f"\nA = {A}, x(0) = {X0} 의 궤적 ({classify(A)})")
print("   t        x        v    원점까지 거리")
for t in TIMES:
    p = x(t)
    print(f"{t:4.1f} {p[0]:8.4f} {p[1]:8.4f} {abs(complex(*p)):10.4f}")
    h = 1e-5                                # 중심차분으로 x' = Ax 를 검사
    dx = [(q - r) / (2 * h) for q, r in zip(x(t + h), x(t - h))]
    Ax = [A[i][0] * p[0] + A[i][1] * p[1] for i in (0, 1)]
    assert all(abs(u - w) < 1e-6 for u, w in zip(dx, Ax))
assert all(abs(u - w) < 1e-12 for u, w in zip(x(0), X0))

node = solver(CASES[0][1], (3.0, 1.0))      # 판서 예제: x(t) = 2e^(-t)(1,1) + e^(-3t)(1,-1)
exact = (2 * cmath.exp(-1).real + cmath.exp(-3).real, 2 * cmath.exp(-1).real - cmath.exp(-3).real)
print(f"\n식는 두 물체, x(0) = (3, 1): x(1) = ({node(1)[0]:.4f}, {node(1)[1]:.4f})")
assert all(abs(u - w) < 1e-12 for u, w in zip(node(1), exact))
print("PASS 고윳값으로 평형점 4개 분류, 고유벡터로 만든 해가 x′ = Ax 와 초깃값을 만족")
