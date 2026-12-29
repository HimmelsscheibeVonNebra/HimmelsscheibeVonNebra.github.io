# 13주차 · 대각화와 거듭제곱 (피보나치, 마르코프 연쇄, 페이지랭크)
from fractions import Fraction as F
from math import sqrt

FIB_N = 30
MARKOV = [[F(8, 10), F(3, 10)],
          [F(2, 10), F(7, 10)]]                         # 열의 합이 1 인 전이행렬
START = [F(1), F(0)]
LINKS = {0: [1, 2], 1: [2], 2: [0], 3: [2]}             # 쪽 -> 그 쪽이 가리키는 쪽들
DAMPING = 0.85

def matmul(P, Q):
    return [[sum(P[i][k] * Q[k][j] for k in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]

def power(M, k):
    """반복 제곱으로 M^k 를 구한다. 행렬 곱셈 횟수도 센다."""
    result, count = [[int(i == j) for j in range(len(M))] for i in range(len(M))], 0
    while k:
        if k & 1:
            result, count = matmul(result, M), count + 1
        M, k, count = matmul(M, M), k >> 1, count + (k > 1)
    return result, count

Fk, count = power([[1, 1], [1, 0]], FIB_N)
phi, psi = (1 + sqrt(5)) / 2, (1 - sqrt(5)) / 2         # [[1,1],[1,0]] 의 두 고윳값
binet = (phi ** FIB_N - psi ** FIB_N) / sqrt(5)
print(f"피보나치 F({FIB_N}) = {Fk[0][1]} (행렬 곱셈 {count}회), 고윳값 공식 {binet:.3f}")
assert Fk[0][1] == 832040 == round(binet) and count < FIB_N

print("마르코프 연쇄 u_k = M^k u_0")
u, history = START, []
for k in range(6):
    history.append(u)
    formula = [F(3, 5) + F(2, 5) * F(1, 2) ** k, F(2, 5) - F(2, 5) * F(1, 2) ** k]
    print(f"   k = {k}: u = ({float(u[0]):.5f}, {float(u[1]):.5f})   정상 상태와의 차 {float(u[0] - F(3, 5)):.5f}")
    assert u == formula                                 # u_k = (0.6, 0.4) + 0.5^k (0.4, -0.4)
    u = [sum(m * x for m, x in zip(row, u)) for row in MARKOV]
steady = [F(3, 5), F(2, 5)]
assert [sum(m * x for m, x in zip(row, steady)) for row in MARKOV] == steady     # 고윳값 1 의 고유벡터
X, L, Xinv = [[3, 1], [2, -1]], [[1, 0], [0, F(1, 2)]], [[F(1, 5), F(1, 5)], [F(2, 5), F(-3, 5)]]
assert matmul(matmul(X, L), Xinv) == MARKOV             # M = X Λ X^-1
assert history[1] == [F(4, 5), F(1, 5)] and history[2] == [F(7, 10), F(3, 10)]

n = len(LINKS)
G = [[(1 - DAMPING) / n + (DAMPING / len(LINKS[i]) if j in LINKS[i] else 0) for i in range(n)] for j in range(n)]
rank, steps = [1 / n] * n, 0
while True:
    new = [sum(g * r for g, r in zip(row, rank)) for row in G]
    steps += 1
    change = sum(abs(a - b) for a, b in zip(new, rank))
    rank = new
    if steps <= 3:
        print(f"   {steps}회: " + "  ".join(f"{r:.4f}" for r in rank))
    if change < 1e-12:
        break
print(f"페이지랭크 ({steps}회 반복): " + "  ".join(f"쪽 {i} = {r:.4f}" for i, r in enumerate(rank)))
assert abs(sum(rank) - 1) < 1e-9 and rank[2] > rank[0] > rank[1] > rank[3]
assert abs(rank[3] - (1 - DAMPING) / n) < 1e-12         # 들어오는 링크가 없는 쪽
assert all(abs(sum(g * r for g, r in zip(row, rank)) - x) < 1e-9 for row, x in zip(G, rank))    # G r = r
print("PASS F(30) = 832040, 마르코프 정상 상태 (0.6, 0.4), 페이지랭크 순위 2 > 0 > 1 > 3")
