# 7주차 실습: 커밋 그래프에서 병합 기준(merge base)을 찾고 3-way 병합을 한다 (git 없이 모형으로)
PARENTS = {                     # 커밋: 부모 커밋들
    "C0": [], "C1": ["C0"],
    "C2": ["C1"], "C4": ["C2"],             # main:    C1 - C2 - C4
    "C3": ["C1"], "C5": ["C3"],             # feature: C1 - C3 - C5
}
SNAPSHOT = {                    # 커밋 시점의 파일 → 내용 (파일 하나를 한 덩어리로 단순화)
    "C1": {"README": "v1", "room.py": "max=2", "fee.py": "rate=1000", "ui.py": "list"},
    "C4": {"README": "v2", "room.py": "max=2", "fee.py": "rate=1200", "ui.py": "list", "log.py": "on"},
    "C5": {"README": "v1", "room.py": "max=3", "fee.py": "rate=1500"},
}


def ancestors(commit):
    seen, stack = set(), [commit]
    while stack:
        c = stack.pop()
        if c not in seen:
            seen.add(c)
            stack.extend(PARENTS[c])
    return seen                                  # 자기 자신을 포함한다


def merge_base(a, b):
    common = ancestors(a) & ancestors(b)
    best = [c for c in common if not any(c != d and c in ancestors(d) for d in common)]
    return sorted(best)[0]                       # 다른 공통 조상의 조상이 아닌 것


def three_way(base, ours, theirs):
    merged, conflicts = {}, []
    for path in sorted(set(base) | set(ours) | set(theirs)):
        b, o, t = base.get(path), ours.get(path), theirs.get(path)   # None = 파일 없음
        if o == t:
            value, why = o, "양쪽 같음"
        elif o == b:
            value, why = t, "theirs 만 변경"
        elif t == b:
            value, why = o, "ours 만 변경"
        else:
            value, why = None, "충돌"
            conflicts.append(path)
        if value is not None:
            merged[path] = value
        print(f"  {path:8s} base={str(b):10s} ours={str(o):10s} theirs={str(t):10s} → {str(value):10s} ({why})")
    return merged, conflicts


print("C4 의 조상:", sorted(ancestors("C4")), " C5 의 조상:", sorted(ancestors("C5")))
base = merge_base("C4", "C5")
print("merge base(C4, C5) =", base)
merged, conflicts = three_way(SNAPSHOT[base], SNAPSHOT["C4"], SNAPSHOT["C5"])
print("병합 결과:", merged, " 충돌:", conflicts)
assert base == "C1" and conflicts == ["fee.py"]
assert merged == {"README": "v2", "log.py": "on", "room.py": "max=3"}

ff = merge_base("C2", "C4") == "C2"              # 한쪽이 다른 쪽의 조상이면 포인터만 옮긴다
print("C2 에 C4 를 병합: fast-forward 가능 =", ff)
assert ff and merge_base("C4", "C5") != "C4"
print("PASS merge base C1, 자동 병합 3개 파일, 충돌 1개(fee.py), ui.py 는 삭제 반영")
