# 3주차 · 행렬 연산
from itertools import product

A = [[1, 2],
     [3, 4]]
B = [[0, 1],
     [1, 0]]
X = [5, 6]
EDGES = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]        # 정점 4개인 무방향 그래프

COUNT = 0

def matmul(P, Q):
    global COUNT
    assert len(P[0]) == len(Q), "앞 행렬의 열 수와 뒤 행렬의 행 수가 같아야 한다"
    COUNT += len(P) * len(Q[0]) * len(Q)                # 스칼라 곱셈 횟수
    return [[sum(P[i][k] * Q[k][j] for k in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]

def transpose(P):
    return [list(col) for col in zip(*P)]

def show(name, P):
    print(f"{name} = {P}")

col = lambda P, j: [row[j] for row in P]
Ax = [sum(a * x for a, x in zip(row, X)) for row in A]
by_columns = [X[0] * a + X[1] * b for a, b in zip(col(A, 0), col(A, 1))]
print(f"Ax: 행 관점 {Ax}, 열 관점 {X[0]}·{col(A, 0)} + {X[1]}·{col(A, 1)} = {by_columns}")
assert Ax == by_columns == [17, 39]

AB, BA = matmul(A, B), matmul(B, A)
show("AB", AB)
show("BA", BA)
assert AB == [[2, 1], [4, 3]] and BA == [[3, 4], [1, 2]] and AB != BA     # 교환법칙은 성립하지 않는다
C = [[1, 1], [0, 2]]
assert matmul(matmul(A, B), C) == matmul(A, matmul(B, C))                 # 결합법칙
assert transpose(AB) == matmul(transpose(B), transpose(A))                # (AB)^T = B^T A^T

M = [[2, 4, -2], [4, 9, -3], [-2, -3, 7]]
E21 = [[1, 0, 0], [-2, 1, 0], [0, 0, 1]]                # 행 2 에서 2·행 1 을 뺀다
show("E21·M", matmul(E21, M))
assert matmul(E21, M)[1] == [0, 1, 1]

COUNT = 0
matmul([[1, 2, 3], [4, 5, 6]], [[1, 0, 0, 1], [0, 1, 0, 1], [0, 0, 1, 1]])
print(f"2x3 행렬과 3x4 행렬의 곱: 스칼라 곱셈 {COUNT}회")
assert COUNT == 2 * 3 * 4

n = 4
G = [[0] * n for _ in range(n)]
for u, v in EDGES:
    G[u][v] = G[v][u] = 1
G2 = matmul(G, G)
G3 = matmul(G2, G)
print("인접행렬 G 의 거듭제곱")
for i in range(n):
    print(f"  G {G[i]}   G^2 {G2[i]}   G^3 {G3[i]}")
walks = lambda i, j, k: sum(1 for mid in product(range(n), repeat=k - 1)
                            if all(G[a][b] for a, b in zip((i,) + mid, mid + (j,))))
assert all(G2[i][j] == walks(i, j, 2) and G3[i][j] == walks(i, j, 3) for i in range(n) for j in range(n))
triangles = sum(G3[i][i] for i in range(n)) // 6
print(f"길이 2 보행 0->0: {G2[0][0]}개 (정점 0 의 차수), 길이 3 보행 0->2: {G3[0][2]}개, 삼각형 {triangles}개")
assert G2[0][0] == 3 and triangles == 2
print("PASS AB != BA, (AB)^T = B^T A^T, G^k 의 (i,j) 성분 = 길이 k 보행의 수, 삼각형 2개")
