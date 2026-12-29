# 12주차 실습: 벨-라파듈라(기밀성)와 비바(무결성) 규칙 검사기
LEVELS = {"공개": 0, "대외비": 1, "비밀": 2}
SUBJECTS = {"소령": ("비밀", {"작전", "인사"}), "병장": ("대외비", {"작전"}), "방문자": ("공개", set())}
OBJECTS = {"작전계획": ("비밀", {"작전"}), "인사기록": ("대외비", {"인사"}),
           "훈련일정": ("대외비", {"작전"}), "게시판": ("공개", set())}


def dominates(a, b):
    """레이블 a 가 b 를 지배한다: 등급이 같거나 높고, 범주를 모두 포함한다."""
    return LEVELS[a[0]] >= LEVELS[b[0]] and a[1] >= b[1]


def blp(subject, obj, op):
    """기밀성: 위로 읽지 않는다(단순 보안 속성), 아래로 쓰지 않는다(*-속성)."""
    s, o = SUBJECTS[subject], OBJECTS[obj]
    return dominates(s, o) if op == "읽기" else dominates(o, s)


def biba(subject, obj, op):
    """무결성: 레이블을 무결성 등급으로 읽으면 방향이 반대다. 아래를 읽지 않고 위로 쓰지 않는다."""
    s, o = SUBJECTS[subject], OBJECTS[obj]
    return dominates(o, s) if op == "읽기" else dominates(s, o)


print("주체    객체      연산  BLP   비바")
decisions = {}
for subject in SUBJECTS:
    for obj in OBJECTS:
        for op in ("읽기", "쓰기"):
            decisions[subject, obj, op] = (blp(subject, obj, op), biba(subject, obj, op))
            b, i = ("허용" if x else "거부" for x in decisions[subject, obj, op])
            print(f"{subject:<5} {obj:<6} {op}  {b}  {i}")

assert decisions["소령", "작전계획", "읽기"][0] and not decisions["병장", "작전계획", "읽기"][0]     # 위로 읽기 금지
assert not decisions["소령", "게시판", "쓰기"][0] and decisions["방문자", "작전계획", "쓰기"][0]     # 아래로 쓰기 금지
assert not decisions["병장", "인사기록", "읽기"][0]                  # 등급은 같아도 범주가 없으면 거부
assert decisions["병장", "훈련일정", "읽기"] == (True, True) and decisions["병장", "훈련일정", "쓰기"] == (True, True)
blp_ok = sum(d[0] for d in decisions.values())
biba_ok = sum(d[1] for d in decisions.values())
both = sum(d[0] and d[1] for d in decisions.values())
print(f"전체 {len(decisions)}건 가운데 BLP 허용 {blp_ok}건, 비바 허용 {biba_ok}건, 둘 다 허용 {both}건")

# 정보 흐름 확인: BLP 가 허용한 읽기와 쓰기를 이어도 정보가 아래로 내려가지 않는다
leaks = [(s, src, dst) for s in SUBJECTS for src in OBJECTS for dst in OBJECTS
         if blp(s, src, "읽기") and blp(s, dst, "쓰기") and not dominates(OBJECTS[dst], OBJECTS[src])]
print("BLP 아래에서 '읽고 더 낮은 곳에 쓰기'가 가능한 경우:", leaks)
assert leaks == []
assert both == sum(SUBJECTS[s] == OBJECTS[o] for s in SUBJECTS for o in OBJECTS) * 2
print(f"PASS BLP 허용 {blp_ok}건, 비바 허용 {biba_ok}건, 둘 다 허용 {both}건(레이블이 같은 경우뿐), 아래로 흐르는 경로 0건")
