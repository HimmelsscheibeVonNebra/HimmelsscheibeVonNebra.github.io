# 6주차 · 일관성 모형 검사기: 작은 실행 기록이 선형화 가능한지, 순차 일관성을 만족하는지 전수 조사한다
from itertools import permutations

# 연산: (이름, 클라이언트, 종류, 값, 호출 시각, 응답 시각). 레지스터 x 의 처음 값은 0
H1 = [("w1", "A", "write", 1, 0, 4), ("r1", "B", "read", 1, 2, 6), ("r2", "C", "read", 1, 7, 9)]
H2 = [("w1", "A", "write", 1, 0, 2), ("r1", "B", "read", 0, 3, 5), ("r2", "B", "read", 1, 6, 8)]
H3 = [("w1", "A", "write", 1, 0, 2), ("r1", "B", "read", 1, 3, 5), ("r2", "B", "read", 0, 6, 8)]
H4 = [("w1", "A", "write", 1, 0, 6), ("w2", "B", "write", 2, 1, 5), ("r1", "C", "read", 1, 7, 8), ("r2", "D", "read", 2, 7, 9)]

def legal(sequence, initial=0):
    """레지스터의 순차 명세: 읽기는 가장 최근에 쓴 값을 돌려준다."""
    value = initial
    for _, _, kind, v, _, _ in sequence:
        if kind == "write":
            value = v
        elif v != value:
            return False
    return True

def must_precede(a, b, model):
    if model == "linearizable":                          # 실시간 순서: a 가 끝난 뒤 b 가 시작했다
        return a[5] < b[4]
    return a[1] == b[1] and a[5] < b[4]                  # 순차 일관성: 같은 클라이언트 안의 순서만

def witnesses(history, model):
    found = []
    for order in permutations(history):
        respects = all(not must_precede(order[j], order[i], model)
                       for i in range(len(order)) for j in range(i + 1, len(order)))
        if respects and legal(order):
            found.append(" ".join(op[0] for op in order))
    return found

print("기록  연산 수  후보 순열  선형화 가능  순차 일관성  선형화 순서의 예")
result = {}
for name, history in (("H1", H1), ("H2", H2), ("H3", H3), ("H4", H4)):
    lin, seq = witnesses(history, "linearizable"), witnesses(history, "sequential")
    result[name] = (len(lin), len(seq))
    total = len(list(permutations(history)))
    print(f"{name}     {len(history)}       {total:>3}      {'예' if lin else '아니오':<6}({len(lin)})   {'예' if seq else '아니오':<6}({len(seq)})   {lin[0] if lin else (seq[0] + ' (순차만)' if seq else '없음')}")

print("\nH2 를 그림으로 (시각 0~8):")
for name, client, kind, v, start, end in H2:
    bar = " " * start + "|" + "-" * (end - start - 1) + "|"
    print(f"  {client} {bar:<10} {name}: {kind}({v})")

assert all(lin <= seq for lin, seq in result.values())   # 선형화 가능하면 순차 일관성도 만족한다
assert result == {"H1": (1, 2), "H2": (0, 1), "H3": (0, 0), "H4": (0, 2)}
assert witnesses(H2, "sequential") == ["r1 w1 r2"]
print("PASS H1 은 선형화 가능, H2 와 H4 는 순차 일관성만 만족, H3 은 둘 다 만족하지 않는다")
