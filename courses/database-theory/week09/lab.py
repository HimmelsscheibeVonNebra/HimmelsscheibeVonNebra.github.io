# 9주차 · 정규형 판정, BCNF 분해, 추적(chase)으로 무손실 조인 검사
from itertools import combinations

CASES = [                                                 # (이름, 스키마, 함수 종속)
    ("R1", "ABCD", [("AB", "C"), ("A", "D")]),            # 부분 종속
    ("R2", "ABC", [("A", "B"), ("B", "C")]),              # 이행 종속
    ("R3", "SJT", [("SJ", "T"), ("T", "J")]),             # 학생 S, 과목 J, 교수 T
    ("R4", "ABC", [("A", "BC")]),
]


def closure(attrs, fds):
    result = set(attrs)
    while True:
        new = {a for l, r in fds if set(l) <= result for a in r} - result
        if not new:
            return result
        result |= new


def subsets(attrs):
    return [set(c) for n in range(1, len(attrs)) for c in combinations(sorted(attrs), n)]


def keys_of(schema, fds):
    supers = [x for x in subsets(schema) + [set(schema)] if closure(x, fds) >= set(schema)]
    return [k for k in supers if not any(s < k for s in supers)]


def normal_form(schema, fds):
    keys = keys_of(schema, fds)
    prime = set().union(*keys)
    single = [(set(l), a) for l, r in fds for a in r if a not in l]
    if all(closure(l, fds) >= set(schema) for l, _ in single):
        return "BCNF"
    if all(closure(l, fds) >= set(schema) or a in prime for l, a in single):
        return "3NF"
    partial = any((closure(x, fds) - x) - prime for k in keys for x in subsets(k))
    return "1NF" if partial else "2NF"


def bcnf_decompose(schema, fds):
    """위반 X→Y 를 찾아 (X⁺ ∩ R) 과 (R − X⁺) ∪ X 로 나누기를 되풀이한다."""
    for x in subsets(schema):
        inside = closure(x, fds) & set(schema)
        if inside != x and inside != set(schema):         # X 가 무언가를 결정하지만 수퍼키는 아니다
            return bcnf_decompose(inside, fds) + bcnf_decompose((set(schema) - inside) | x, fds)
    return ["".join(sorted(schema))]


def lossless(schema, parts, fds, show=False):
    """추적 표: 행 = 분해된 릴레이션, 그 릴레이션에 있는 속성은 'a', 없으면 'b행번호'."""
    rows = [{c: "a" if c in p else f"b{i}" for c in schema} for i, p in enumerate(parts, start=1)]
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            for r1, r2 in combinations(rows, 2):
                if all(r1[c] == r2[c] for c in lhs):
                    for c in rhs:
                        if r1[c] != r2[c]:                # 두 기호를 같게 만든다. 'a' 가 있으면 'a' 로
                            new, old = sorted([r1[c], r2[c]])
                            for r in rows:
                                r[c] = new if r[c] == old else r[c]
                            changed = True
    if show:
        print("         " + "   ".join(schema))
        for p, r in zip(parts, rows):
            print(f"    {p:4s} " + " ".join(f"{r[c]:3s}" for c in schema))
    return any(all(v == "a" for v in r.values()) for r in rows)


results = {}
for name, schema, fds in CASES:
    keys = sorted("".join(c for c in schema if c in k) for k in keys_of(schema, fds))
    parts = bcnf_decompose(schema, fds)
    results[name] = (normal_form(schema, fds), parts)
    print(f"{name}({schema}) 키 {keys}  정규형 {results[name][0]}  BCNF 분해 {parts}")
    assert lossless(schema, parts, fds) and all(bcnf_decompose(p, fds) == [p] for p in parts)
print("R3 의 분해 {JT, ST} 추적 표:")
assert lossless("SJT", ["JT", "ST"], CASES[2][2], show=True)
print("R(ABC), A→B 를 {AB, BC} 로 나눈 추적 표:")
assert not lossless("ABC", ["AB", "BC"], [("A", "B")], show=True)
assert [results[n][0] for n in ("R1", "R2", "R3", "R4")] == ["1NF", "2NF", "3NF", "BCNF"]
assert results["R1"][1] == ["AD", "ABC"] and results["R2"][1] == ["BC", "AB"] and results["R3"][1] == ["JT", "ST"]
print("PASS R1 1NF, R2 2NF, R3 3NF, R4 BCNF — BCNF 분해는 모두 무손실이다")
