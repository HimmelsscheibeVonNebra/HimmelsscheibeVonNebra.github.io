# 14주차: SAT 의 전수 탐색과 증명서 검증을 나란히 놓고 비용을 센다 (탐색 2^n, 검증은 식의 크기).
from itertools import product

# CNF: 절의 리스트. 리터럴 k 는 변수 x_k, -k 는 ¬x_k.
EXAMPLE = [[1, -2, 3], [-1, 2], [-3, 4], [-1, -4], [2, 3]]
UNSAT = [[1, 2], [-1, 2], [1, -2], [-1, -2]]
MAX_N = 12


def verify(cnf, assignment):
    """증명서(변수 → 참/거짓)가 식을 만족하는지 확인한다. (결과, 살펴본 리터럴 수)"""
    looked = 0
    for clause in cnf:
        for lit in clause:
            looked += 1
            if assignment[abs(lit)] == (lit > 0):
                break                          # 이 절은 참이다
        else:
            return False, looked               # 참인 리터럴이 없는 절이 있다
    return True, looked


def brute_force(cnf):
    """모든 배정을 000…0 부터 차례로 시도한다. (찾은 배정 또는 None, 시도한 배정 수)"""
    n = max(abs(lit) for clause in cnf for lit in clause)
    for tried, bits in enumerate(product([False, True], repeat=n), 1):
        assignment = dict(zip(range(1, n + 1), bits))
        if verify(cnf, assignment)[0]:
            return assignment, tried
    return None, 2 ** n


def chain(n):
    """x1 ∧ (¬x1 ∨ x2) ∧ … ∧ (¬x(n-1) ∨ xn): 모두 참인 배정 하나만 만족한다."""
    return [[1]] + [[-k, k + 1] for k in range(1, n)]


model, tried = brute_force(EXAMPLE)
bits = "".join("1" if model[k] else "0" for k in sorted(model))
print(f"예제 식: {tried}번째 배정 x1..x4 = {bits} 에서 만족, 검증은 리터럴 {verify(EXAMPLE, model)[1]}개 확인")
assert (bits, tried) == ("0011", 4)
print("만족 불가능한 식:", brute_force(UNSAT), "(4개를 모두 시도해야 '없다'고 말할 수 있다)")
assert brute_force(UNSAT) == (None, 4)

print("  n  식의 크기  탐색이 시도한 배정  검증이 본 리터럴")
for n in range(2, MAX_N + 1, 2):
    cnf = chain(n)
    model, tried = brute_force(cnf)
    ok, looked = verify(cnf, model)
    size = sum(len(c) for c in cnf)
    print(f"{n:>3} {size:>8} {tried:>14} {looked:>14}")
    assert ok and tried == 2 ** n and looked == size == 2 * n - 1
wrong = {**model, MAX_N: False}
print("틀린 증명서 검증:", verify(chain(MAX_N), wrong))
assert verify(chain(MAX_N), wrong) == (False, 2 * MAX_N - 1)
print(f"PASS n = {MAX_N} 에서 탐색 {2 ** MAX_N}번, 검증은 리터럴 {2 * MAX_N - 1}개 — 검증은 다항 시간, 전수 탐색은 지수 시간")
