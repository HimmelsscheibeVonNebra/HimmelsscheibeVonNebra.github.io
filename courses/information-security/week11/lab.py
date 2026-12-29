# 11주차 실습: 유닉스 권한 비트 평가기와 RBAC 검사기
USERS = {"mina": (1001, {1001, 2000}), "joon": (1002, {1002, 2000}), "guest": (1003, {1003})}   # uid, 속한 gid
FILES = {"report.txt": (1001, 2000, 0o640), "run.sh": (1001, 2000, 0o750),
         "odd.txt": (1001, 2000, 0o064), "public.txt": (1002, 1002, 0o644)}                 # 소유자, 그룹, 모드
BIT = {"r": 4, "w": 2, "x": 1}


def mode_string(mode):
    return "".join(c if mode >> (8 - i) & 1 else "-" for i, c in enumerate("rwxrwxrwx"))


def allowed(user, name, want):
    """소유자 -> 그룹 -> 기타 가운데 처음 맞는 한 칸만 본다."""
    uid, gids = USERS[user]
    owner, group, mode = FILES[name]
    if uid == owner:
        cls, bits = "소유자", mode >> 6 & 7
    elif group in gids:
        cls, bits = "그룹", mode >> 3 & 7
    else:
        cls, bits = "기타", mode & 7
    return bool(bits & BIT[want]), cls


print("파일        모드  문자열")
for name, (_, _, mode) in FILES.items():
    print(f"{name:<11} {mode:03o}   {mode_string(mode)}")
assert mode_string(0o640) == "rw-r-----" and mode_string(0o750) == "rwxr-x---"

checks = [("mina", "report.txt", "w", True), ("joon", "report.txt", "r", True), ("joon", "report.txt", "w", False),
          ("guest", "report.txt", "r", False), ("joon", "run.sh", "x", True), ("guest", "run.sh", "x", False),
          ("mina", "odd.txt", "r", False), ("joon", "odd.txt", "w", True), ("guest", "odd.txt", "r", True)]
print("\n사용자  파일        요청  적용된 칸  결과")
for user, name, want, expected in checks:
    ok, cls = allowed(user, name, want)
    print(f"{user:<6} {name:<11} {want}     {cls:<4}    {'허용' if ok else '거부'}")
    assert ok == expected

# RBAC: 사용자 -> 역할 -> 권한. 권한은 사용자에게 직접 주지 않는다.
ROLE_PERMS = {"학생": {"성적:조회"}, "조교": {"성적:조회", "성적:입력"}, "교수": {"성적:조회", "성적:입력", "성적:확정"}}
USER_ROLES = {"mina": {"학생"}, "joon": {"학생", "조교"}, "prof": {"교수"}}
EXCLUSIVE = [("성적:입력", "성적:확정")]      # 직무 분리: 한 사람이 둘 다 가지면 안 되는 권한 쌍


def permissions(user):
    return set().union(*(ROLE_PERMS[r] for r in USER_ROLES[user]))


print("\n사용자  역할            성적:조회 성적:입력 성적:확정")
for user in USER_ROLES:
    row = ["O" if p in permissions(user) else "-" for p in ("성적:조회", "성적:입력", "성적:확정")]
    print(f"{user:<6} {'+'.join(sorted(USER_ROLES[user])):<10}   {'         '.join(row)}")
assert permissions("joon") == {"성적:조회", "성적:입력"} and "성적:확정" not in permissions("joon")
violations = [u for u in USER_ROLES for a, b in EXCLUSIVE if {a, b} <= permissions(u)]
print("직무 분리 위반:", violations)
assert violations == ["prof"]
print("PASS 권한 비트 판정 9건(허용 5, 거부 4)과 RBAC 권한 표, 직무 분리 위반 1건")
