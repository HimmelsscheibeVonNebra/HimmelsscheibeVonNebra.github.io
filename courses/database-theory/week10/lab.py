# 10주차 · 3NF 합성, 종속성 보존 검사, 다치 종속(4NF)
from itertools import combinations

R = "ABCDE"
F = [("A", "B"), ("BC", "D"), ("D", "E"), ("AC", "E"), ("BC", "E")]   # 최소 덮개가 아닌 채로 준다
SJT = ("SJT", [("SJ", "T"), ("T", "J")])                  # 9주차의 수강(학생, 과목, 교수)
CTB = [("DB", "김", "개론"), ("DB", "김", "연습"), ("DB", "이", "개론"), ("DB", "이", "연습"),
       ("OS", "박", "원리")]                               # (과목, 교수, 교재): 과목 →→ 교수 | 교재


def closure(attrs, fds):
    result = set(attrs)
    while True:
        new = {a for l, r in fds if set(l) <= result for a in r} - result
        if not new:
            return result
        result |= new


def minimal_cover(fds):
    cover = [(l, a) for l, r in fds for a in r]
    for i, (lhs, a) in enumerate(cover):
        for x in lhs:
            if len(cover[i][0]) > 1 and a in closure(cover[i][0].replace(x, ""), cover):
                cover[i] = (cover[i][0].replace(x, ""), a)
    cover = list(dict.fromkeys(cover))
    for fd in list(cover):
        rest = [g for g in cover if g != fd]
        if fd[1] in closure(fd[0], rest):
            cover = rest
    return cover


def synthesize_3nf(schema, fds):
    cover = minimal_cover(fds)
    grouped = {}
    for lhs, a in cover:                                  # 1. 왼쪽이 같은 종속을 묶어 릴레이션 하나로
        grouped[lhs] = grouped.get(lhs, lhs) + a
    parts = list(grouped.values())
    keys = [c for n in range(1, len(schema) + 1) for c in combinations(schema, n) if closure(c, fds) == set(schema)]
    key = "".join(keys[0])                                # 가장 작은 수퍼키 = 후보 키 하나
    if not any(closure(p, fds) == set(schema) for p in parts):
        parts.append(key)                                 # 2. 키를 담은 릴레이션이 없으면 더한다
    parts = [p for p in parts if not any(set(p) < set(q) for q in parts)]   # 3. 다른 것에 포함되면 뺀다
    return cover, key, parts


def preserved(parts, fds):
    """분해된 릴레이션들 안에서만 폐포를 키워 원래 종속 X→Y 가 유도되는지 본다."""
    lost = []
    for lhs, rhs in fds:
        z = set(lhs)
        while True:
            new = set().union(*[closure(z & set(p), fds) & set(p) for p in parts]) - z
            if not new:
                break
            z |= new
        if not set(rhs) <= z:
            lost.append(f"{lhs}→{rhs}")
    return lost


def mvd_holds(rows, x, y):                                # x →→ y: x 가 같은 두 튜플의 y 를 맞바꾼 튜플도 있다
    return all(tuple(t[i] if i in x or i in y else u[i] for i in range(len(t))) in rows
               for t in rows for u in rows if all(t[i] == u[i] for i in x))


cover, key, parts = synthesize_3nf(R, F)
print("최소 덮개:", [f"{l}→{a}" for l, a in cover])
print("후보 키:", key, "  3NF 합성 결과:", parts, "  잃은 종속:", preserved(parts, F) or "없음")
assert cover == [("A", "B"), ("BC", "D"), ("D", "E")] and key == "AC"
assert parts == ["AB", "BCD", "DE", "AC"] and preserved(parts, F) == []

schema, fds = SJT
print("SJT 의 BCNF 분해 {JT, ST} 가 잃은 종속:", preserved(["JT", "ST"], fds))
_, _, sjt_parts = synthesize_3nf(schema, fds)
print("SJT 의 3NF 합성 결과:", sjt_parts, "  잃은 종속:", preserved(sjt_parts, fds) or "없음")
assert preserved(["JT", "ST"], fds) == ["SJ→T"] and sjt_parts == ["SJT"]

rows = set(CTB)
ct, cb = {r[:2] for r in rows}, {(r[0], r[2]) for r in rows}
rejoined = {(c, t, b) for c, t in ct for c2, b in cb if c == c2}
print(f"과목 →→ 교수 성립: {mvd_holds(rows, [0], [1])}   CTB {len(rows)}행 → CT {len(ct)}행 + CB {len(cb)}행, 다시 조인 {len(rejoined)}행")
assert mvd_holds(rows, [0], [1]) and rejoined == rows and (len(ct), len(cb)) == (3, 3)
broken = rows - {("DB", "이", "연습")}
print("('DB', '이', '연습') 을 지우면 과목 →→ 교수 성립:", mvd_holds(broken, [0], [1]))
assert not mvd_holds(broken, [0], [1])
print("PASS 3NF 합성 {AB, BCD, DE, AC} 는 종속을 보존하고, {JT, ST} 는 SJ→T 를 잃는다")
