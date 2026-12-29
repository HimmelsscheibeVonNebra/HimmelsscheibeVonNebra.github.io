# 12주차 실습: 파일 잠금 다섯 상태 모형 (src/os_unix.c 의 unixLock 머리 주석을 옮긴 것)
# 실제로 잠그는 것은 파일의 세 곳이다: pending 바이트, reserved 바이트, shared 바이트 범위.
# 읽기 잠금(R)은 여럿이 함께, 쓰기 잠금(W)은 혼자만 가질 수 있다.
PENDING_BYTE = 0x40000000
RESERVED_BYTE = PENDING_BYTE + 1
SHARED_FIRST, SHARED_SIZE = PENDING_BYTE + 2, 510
NAMES = ["UNLOCKED", "SHARED", "RESERVED", "PENDING", "EXCLUSIVE"]
OK, BUSY = "SQLITE_OK", "SQLITE_BUSY"

held = {"pending": {}, "reserved": {}, "shared": {}}      # 영역 -> {연결: 'R' 또는 'W'}
state = {}                                                # 연결 -> 잠금 상태 번호


def os_lock(region, conn, mode):
    """POSIX 식 범위 잠금: W 는 다른 보유자가 없을 때만, R 은 다른 W 가 없을 때만 성공."""
    others = [m for c, m in held[region].items() if c != conn]
    if (mode == "W" and others) or (mode == "R" and "W" in others):
        return False
    held[region][conn] = mode
    return True


def lock(conn, want):
    cur = state.get(conn, 0)
    target = NAMES.index(want)
    if cur >= target:
        return OK
    assert cur != 0 or want == "SHARED", "UNLOCKED 에서는 SHARED 만 요청한다"
    assert want != "PENDING", "PENDING 은 직접 요청하지 않는다"
    if want == "SHARED":
        if not os_lock("pending", conn, "R"):             # pending 을 잠깐 읽기 잠금
            return BUSY
        got = os_lock("shared", conn, "R")
        del held["pending"][conn]
        if not got:
            return BUSY
    elif want == "RESERVED":
        assert cur == 1, "RESERVED 는 SHARED 를 가진 뒤에 요청한다"
        if not os_lock("reserved", conn, "W"):
            return BUSY
    else:                                                 # EXCLUSIVE
        if cur == 2:                                      # RESERVED 에서 올 때만 PENDING 을 거친다
            if not os_lock("pending", conn, "W"):         # 새 SHARED 를 막는다
                return BUSY
            state[conn] = 3
        if not os_lock("shared", conn, "W"):              # 남은 읽는 쪽이 있으면 PENDING 에 머문다
            return BUSY
    state[conn] = target
    return OK


def unlock(conn):
    for region in held.values():
        region.pop(conn, None)
    state[conn] = 0


SCRIPT = [("A", "SHARED"), ("B", "SHARED"), ("A", "RESERVED"), ("B", "RESERVED"), ("C", "SHARED"),
          ("A", "EXCLUSIVE"), ("D", "SHARED"), ("B", None), ("C", None), ("A", "EXCLUSIVE"), ("B", "SHARED")]
print(f"{'요청':<16}{'결과':<13}상태")
log = []
for conn, want in SCRIPT:
    rc = lock(conn, want) if want else unlock(conn) or OK
    log.append(rc)
    shown = " ".join(f"{c}={NAMES[s]}" for c, s in sorted(state.items()) if s)
    print(f"{conn + ' ' + (want or '해제'):<16}{rc:<13}{shown}")

assert log == [OK, OK, OK, BUSY, OK, BUSY, BUSY, OK, OK, OK, BUSY]
assert NAMES[state["A"]] == "EXCLUSIVE" and held["shared"] == {"A": "W"}
assert (RESERVED_BYTE, SHARED_FIRST, SHARED_FIRST + SHARED_SIZE - 1) == (0x40000001, 0x40000002, 0x400001FF)


def compatible(mine, other):
    """other 상태의 연결이 있을 때 다른 연결이 mine 상태에 있을 수 있는가(공존 표)."""
    if "UNLOCKED" in (mine, other):
        return True
    return {mine, other} <= {"SHARED", "RESERVED", "PENDING"} and (mine == "SHARED" or other == "SHARED")


print("함께 있을 수 있는 쌍:", [(a, b) for i, a in enumerate(NAMES) for b in NAMES[i:] if i and compatible(a, b)])
assert compatible("SHARED", "PENDING") and not compatible("RESERVED", "RESERVED") and not compatible("SHARED", "EXCLUSIVE")
print("PASS 요청 11건 중 BUSY 4건: 둘째 RESERVED, 읽는 쪽이 남은 EXCLUSIVE, PENDING·EXCLUSIVE 뒤의 SHARED")
