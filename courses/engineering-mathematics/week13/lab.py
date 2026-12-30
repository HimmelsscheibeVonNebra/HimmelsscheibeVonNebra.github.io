# 13주차 · 벡터 미분: 기울기, 발산, 회전
import math

P0 = (1.0, 2.0, 3.0)                 # 자세히 볼 점
U = (1.0, 2.0, 2.0)                  # 방향도함수의 방향 (프로그램이 단위벡터로 만든다)
H = 1e-3                             # 중심차분의 간격
POINTS = [(1, 2, 3), (0, 1, 0), (2, -1, 1), (1, 1, 1)]

def f(x, y, z):                      # 스칼라장
    return x * x * y + y * z

def F(x, y, z):                      # 벡터장
    return (x * x * y, y * z, x * z * z)

def grad_exact(x, y, z):             # 손으로 구한 식 (f, F 를 바꾸면 함께 고친다)
    return (2 * x * y, x * x + z, y)

def div_exact(x, y, z):
    return 2 * x * y + z + 2 * x * z

def curl_exact(x, y, z):
    return (-y, -z * z, -x * x)

def d(g, p, i):                      # g 를 i번째 변수로 편미분 (중심차분)
    a, b = list(p), list(p)
    a[i] += H
    b[i] -= H
    return (g(*a) - g(*b)) / (2 * H)

def comp(G, k):                      # 벡터장 G 의 k번째 성분을 스칼라장으로
    return lambda x, y, z: G(x, y, z)[k]

def grad(g, p):
    return tuple(d(g, p, i) for i in range(3))

def div(G, p):
    return sum(d(comp(G, i), p, i) for i in range(3))

def curl(G, p):
    return (d(comp(G, 2), p, 1) - d(comp(G, 1), p, 2),
            d(comp(G, 0), p, 2) - d(comp(G, 2), p, 0),
            d(comp(G, 1), p, 0) - d(comp(G, 0), p, 1))

fmt = lambda v: "(" + ", ".join(f"{c:.3f}" for c in v) + ")"
close = lambda u, v, tol=1e-5: all(abs(a - b) < tol for a, b in zip(u, v))
print("점            ∇f                      ∇·F      ∇×F")
for p in POINTS:
    g, dv, cu = grad(f, p), div(F, p), curl(F, p)
    print(f"{str(p):13s} {fmt(g):23s} {dv:7.3f}  {fmt(cu)}")
    assert close(g, grad_exact(*p)) and abs(dv - div_exact(*p)) < 1e-5 and close(cu, curl_exact(*p))

g = grad(f, P0)
norm = math.sqrt(sum(c * c for c in g))
u = tuple(c / math.sqrt(sum(k * k for k in U)) for c in U)
Du = sum(a * b for a, b in zip(g, u))                    # 방향도함수 = ∇f · u
step = (f(*(p + H * c for p, c in zip(P0, u))) - f(*(p - H * c for p, c in zip(P0, u)))) / (2 * H)
print(f"점 {P0}: |∇f| = {norm:.4f}, 방향 {fmt(u)} 의 방향도함수 = {Du:.4f} (직접 차분 {step:.4f})")
assert abs(Du - step) < 1e-5 and Du <= norm + 1e-9
t = (-g[1], g[0], 0.0)                                   # ∇f 에 수직인 방향 (등위면의 접선)
print(f"등위면 접선 방향 {fmt(t)} 의 방향도함수 = {sum(a * b for a, b in zip(g, t)):.4f}")

grad_f = lambda x, y, z: grad(f, (x, y, z))
curl_F = lambda x, y, z: curl(F, (x, y, z))
id1 = max(abs(c) for c in curl(grad_f, P0))              # 항등식 1: ∇×(∇f) = 0
id2 = abs(div(curl_F, P0))                               # 항등식 2: ∇·(∇×F) = 0
lap = div(grad_f, P0)                                    # 라플라시안 ∇·(∇f)
print(f"|∇×(∇f)| 최대 성분 = {id1:.1e}, |∇·(∇×F)| = {id2:.1e}, ∇·(∇f) = {lap:.4f}")
assert id1 < 1e-6 and id2 < 1e-6
print(f"PASS ∇f = {fmt(g)}, ∇·F = {div(F, P0):.3f}, ∇×F = {fmt(curl(F, P0))}, 항등식 두 개 성립")
