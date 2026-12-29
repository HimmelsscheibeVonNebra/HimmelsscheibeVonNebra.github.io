# 16주차 · 기말 설계 과제 검사기: 분해안이 BCNF 인지, 무손실인지, 종속을 보존하는지 확인한다
from itertools import combinations

# 대출(M 회원번호, N 회원이름, B 도서번호, T 제목, P 출판사, A 출판사주소, D 대출일, U 반납예정일)
R = "MNBTPADU"
F = [("M", "N"), ("B", "TP"), ("P", "A"), ("MBD", "U")]
DESIGNS = {                                               # 검사할 분해안. "내 설계" 를 고쳐서 다시 실행한다
    "분해 없음": ["MNBTPADU"],
    "주소를 도서에": ["MN", "BTPA", "MBDU"],
    "대출에서 도서 누락": ["MN", "BTP", "PA", "MDU"],
    "내 설계": ["MN", "BTP", "PA", "MBDU"],
}
LOANS = [  # 표본 인스턴스 (M, N, B, T, P, A, D, U)
    (1, "김", 10, "DB", "가람", "서울", "03-02", "03-16"), (1, "김", 11, "OS", "가람", "서울", "03-02", "03-16"),
    (2, "이", 10, "DB", "가람", "서울", "03-20", "04-03"), (2, "이", 12, "NW", "나래", "부산", "03-20", "04-03"),
    (3, "박", 12, "NW", "나래", "부산", "04-05", "04-19"), (1, "김", 10, "DB", "가람", "서울", "04-10", "04-24"),
]


def closure(attrs, fds):
    result = set(attrs)
    while True:
        new = {a for l, r in fds if set(l) <= result for a in r} - result
        if not new:
            return result
        result |= new


def bcnf_violation(part, fds):                            # 분해된 릴레이션 안에서 수퍼키가 아닌 결정자를 찾는다
    for n in range(1, len(part)):
        for x in combinations(part, n):
            inside = closure(x, fds) & set(part)
            if inside != set(x) and inside != set(part):
                return "".join(x) + "→" + "".join(c for c in part if c in inside - set(x))
    return None


def lossless(schema, parts, fds):                         # 추적(chase): 9주차와 같은 표
    rows = [{c: "a" if c in p else f"b{i}" for c in schema} for i, p in enumerate(parts)]
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            for r1, r2 in combinations(rows, 2):
                for c in rhs:
                    if all(r1[k] == r2[k] for k in lhs) and r1[c] != r2[c]:
                        new, old = sorted([r1[c], r2[c]])
                        for r in rows:
                            r[c] = new if r[c] == old else r[c]
                        changed = True
    return any(set(r.values()) == {"a"} for r in rows)


def lost_fds(parts, fds):                                 # 종속성 보존: 10주차와 같은 검사
    lost = []
    for lhs, rhs in fds:
        z, grew = set(lhs), True
        while grew:
            new = set().union(*[closure(z & set(p), fds) & set(p) for p in parts]) - z
            z, grew = z | new, bool(new)
        lost += [] if set(rhs) <= z else [f"{lhs}→{rhs}"]
    return lost


def copies(parts, rows, attr="A"):                        # 표본을 추출해 저장할 때 출판사 주소가 적히는 횟수
    return sum(len({tuple(r[R.index(c)] for c in p) for r in rows}) for p in parts if attr in p)


def satisfies(rows, lhs, rhs):                            # 표본 인스턴스가 함수 종속을 만족하는가
    pick = lambda r, attrs: tuple(r[R.index(c)] for c in attrs)
    return len({pick(r, lhs) for r in rows}) == len({pick(r, lhs + rhs) for r in rows})


report = {}
print(f"{'분해안':14s} {'BCNF 위반':18s} 무손실  잃은 종속   주소 행 수")
for name, parts in DESIGNS.items():
    bad = [f"{p}: {v}" for p in parts if (v := bcnf_violation(p, F))]
    report[name] = (bad, lossless(R, parts, F), lost_fds(parts, F), copies(parts, LOANS))
    b, ok, lost, n = report[name]
    print(f"{name:12s} {(b[0] if b else '없음'):22s} {'예' if ok else '아니오':5s} {str(lost or '없음'):10s} {n:4d}")
assert all(satisfies(LOANS, l, r) for l, r in F) and not satisfies(LOANS, "M", "B")
assert report["분해 없음"] == (["MNBTPADU: M→N"], True, [], 6)
assert report["주소를 도서에"][0] == ["BTPA: P→A"] and report["주소를 도서에"][3] == 3 and not report["대출에서 도서 누락"][1]
assert report["대출에서 도서 누락"][2] == ["MBD→U"]
assert report["내 설계"] == ([], True, [], 2)
print("PASS 내 설계 {MN, BTP, PA, MBDU} 는 BCNF·무손실·종속성 보존을 모두 만족한다")
