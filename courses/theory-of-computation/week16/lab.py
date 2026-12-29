# 16주차: 양화 불 식(QBF)을 재귀로 평가하며 시간(행렬 평가 횟수)과 공간(재귀 깊이)을 따로 센다.
# 식 = (접두부, CNF).  접두부는 [("A" 또는 "E", 변수 번호), …], CNF 는 14주차와 같은 표기.
NEQ = [[1, 2], [-1, -2]]                         # x1 ≠ x2
FORALL_EXISTS = ([("A", 1), ("E", 2)], NEQ)      # ∀x1 ∃x2 (x1 ≠ x2): 참
EXISTS_FORALL = ([("E", 2), ("A", 1)], NEQ)      # ∃x2 ∀x1 (x1 ≠ x2): 거짓
MAX_K = 6


def evaluate(prefix, cnf):
    """(참/거짓, 행렬 평가 횟수, 최대 재귀 깊이).  한 번에 기억하는 것은 현재 배정 하나뿐이다."""
    stats = {"leaves": 0, "depth": 0}
    assignment = {}

    def go(level):
        stats["depth"] = max(stats["depth"], level)
        if level == len(prefix):
            stats["leaves"] += 1
            return all(any(assignment[abs(l)] == (l > 0) for l in clause) for clause in cnf)
        quantifier, var = prefix[level]
        results = []
        for value in (False, True):              # 같은 칸(assignment[var])을 다시 쓴다
            assignment[var] = value
            results.append(go(level + 1))
        del assignment[var]
        return all(results) if quantifier == "A" else any(results)

    return go(0), stats["leaves"], stats["depth"]


def pairs(k):
    """∀x1 ∃y1 … ∀xk ∃yk  ∧ (xi ≠ yi).  변수 번호는 xi = 2i−1, yi = 2i."""
    prefix = [(q, 2 * i - (q == "A")) for i in range(1, k + 1) for q in "AE"]
    cnf = [c for i in range(1, k + 1) for c in ([2 * i - 1, 2 * i], [-(2 * i - 1), -(2 * i)])]
    return prefix, cnf


for name, formula in [("∀x1 ∃x2 (x1 ≠ x2)", FORALL_EXISTS), ("∃x2 ∀x1 (x1 ≠ x2)", EXISTS_FORALL)]:
    value, leaves, depth = evaluate(*formula)
    print(f"{name}: {'참' if value else '거짓'} (행렬 평가 {leaves}번, 깊이 {depth})")
assert evaluate(*FORALL_EXISTS)[0] and not evaluate(*EXISTS_FORALL)[0]      # 양화사 순서가 뜻을 바꾼다

print("  k  변수 수  행렬 평가(시간)  재귀 깊이(공간)")
for k in range(1, MAX_K + 1):
    value, leaves, depth = evaluate(*pairs(k))
    print(f"{k:>3} {2 * k:>6} {leaves:>12} {depth:>12}")
    assert value and leaves == 4 ** k and depth == 2 * k

# SAT 은 양화사가 모두 ∃ 인 특수한 경우다.
sat_prefix = [("E", v) for v in (1, 2, 3)]
print("∃x1∃x2∃x3 로 본 SAT 식:", evaluate(sat_prefix, [[1, 2], [-1, 3], [-2, -3]])[0],
      "/ 만족 불가능한 식:", evaluate(sat_prefix[:2], [[1, 2], [-1, 2], [1, -2], [-1, -2]])[0])
assert evaluate(sat_prefix, [[1, 2], [-1, 3], [-2, -3]])[0]
assert not evaluate(sat_prefix[:2], [[1, 2], [-1, 2], [1, -2], [-1, -2]])[0]
print(f"PASS 변수 {2 * MAX_K}개 QBF 를 행렬 평가 {4 ** MAX_K}번, 재귀 깊이 {2 * MAX_K} 로 평가 — 시간은 지수, 공간은 선형")
