# 3주차 · MDP 와 벨만 방정식: 기계 정비 문제를 연립방정식으로 푼다
from fractions import Fraction as F
from itertools import product

GAMMA = F(9, 10)
S, A = ["좋음", "낡음", "고장"], ["가동", "정비"]
# MODEL[s][a] = (기대 보상, [다음 상태의 확률 3개])
MODEL = [
    [(10, [F(7, 10), F(3, 10), 0]), (0, [1, 0, 0])],
    [(6, [0, F(6, 10), F(4, 10)]), (-3, [1, 0, 0])],
    [(0, [0, 0, 1]), (-20, [1, 0, 0])],
]
n = len(S)

def solve(m, b):                         # 가우스 소거 (분수라서 오차가 없다)
    m = [[F(x) for x in row] + [F(y)] for row, y in zip(m, b)]
    for c in range(n):
        k = next((i for i in range(c, n) if m[i][c] != 0), None)
        if k is None:
            return None                  # 특이 행렬: 해가 없거나 여럿
        m[c], m[k] = m[k], m[c]
        m[c] = [x / m[c][c] for x in m[c]]
        for i in range(n):
            if i != c:
                m[i] = [x - m[i][c] * y for x, y in zip(m[i], m[c])]
    return [row[-1] for row in m]

def induced(pi):                         # 정책 pi[s][a] 가 만드는 보상 벡터 r_π 와 전이 행렬 P_π
    r = [sum(pi[s][a] * MODEL[s][a][0] for a in range(2)) for s in range(n)]
    p = [[sum(pi[s][a] * MODEL[s][a][1][t] for a in range(2)) for t in range(n)] for s in range(n)]
    return r, p

def value(pi, gamma=GAMMA):              # (I − γP_π)V = r_π
    r, p = induced(pi)
    return solve([[int(i == j) - gamma * p[i][j] for j in range(n)] for i in range(n)], r)

def q_values(v):                         # Q(s, a) = r + γ·Σ P(다음)·V(다음)
    return [[r + GAMMA * sum(p * x for p, x in zip(ps, v)) for r, ps in MODEL[s]] for s in range(n)]

def show(v):
    return "  ".join(f"{float(x):8.3f}" for x in v)

half = [[F(1, 2)] * 2] * n
v = value(half)
print("무작위 정책의 V      ", show(v))
q = q_values(v)
assert all(v[s] == sum(half[s][a] * q[s][a] for a in range(2)) for s in range(n))   # 벨만 기대 방정식

r, p = induced(half)                     # 독립 검산: V = Σ γ^k·P^k·r 를 300항까지 더한다
term, total = [float(x) for x in r], [0.0] * n
for k in range(300):
    total = [x + y for x, y in zip(total, term)]
    term = [float(GAMMA) * sum(float(p[i][j]) * term[j] for j in range(n)) for i in range(n)]
print("할인 보상의 합 300항 ", show(total))
assert max(abs(x - float(y)) for x, y in zip(total, v)) < 1e-9

print("\n정책(좋음/낡음/고장)       V(좋음)   V(낡음)   V(고장)")
table = {}
for acts in product(range(2), repeat=n):
    table[acts] = value([[int(a == b) for b in range(2)] for a in acts])
    print("  " + "/".join(A[a] for a in acts) + "      " + show(table[acts]))
star = [max(v[s] for v in table.values()) for s in range(n)]
winners = [acts for acts, v in table.items() if v == star]      # 모든 상태에서 동시에 가장 좋은 정책
assert winners

q = q_values(star)
print("\n최적 행동가치 Q*       가동      정비")
for s in range(n):
    print(f"  {S[s]}           " + show(q[s]) + f"   → {A[q[s].index(max(q[s]))]}")
assert all(star[s] == max(q[s]) for s in range(n))              # 벨만 최적 방정식
assert tuple(row.index(max(row)) for row in q) == winners[0]
print("γ = 1 이면 무작위 정책의 연립방정식은", "풀린다" if value(half, F(1)) else "풀리지 않는다 (특이 행렬)")
assert value(half, F(1)) is None
print("PASS 최적 정책은", "/".join(A[a] for a in winners[0]), "이고 V* 가 벨만 최적 방정식을 정확히 만족한다")
