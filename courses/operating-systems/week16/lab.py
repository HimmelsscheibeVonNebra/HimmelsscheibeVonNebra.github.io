# 16주차 실습: 유닉스 권한 검사와 트랩-에뮬레이트 가상 머신 모니터
READ, WRITE, EXEC = 4, 2, 1
FILES = {"notes.txt": (1000, 100, 0o640), "run.sh": (1000, 100, 0o750),      # 소유자, 그룹, 모드
         "locked": (1000, 100, 0o077), "public": (0, 0, 0o644)}
USERS = {"owner": (1000, {100}), "member": (1001, {100}), "other": (1002, {200}), "root": (0, {0})}
CHECKS = [("owner", "notes.txt", WRITE), ("member", "notes.txt", READ), ("member", "notes.txt", WRITE),
          ("other", "notes.txt", READ), ("member", "run.sh", EXEC), ("owner", "locked", READ),
          ("other", "locked", READ), ("other", "public", WRITE), ("root", "notes.txt", WRITE)]
GUEST = [("mov", 5), ("cli",), ("add", 3), ("out", 0x3F8, "A"), ("sti",), ("add", 1), ("hlt",)]
PRIVILEGED = {"cli", "sti", "out", "hlt"}


def allowed(user, name, want):
    uid, groups = USERS[user]
    owner, group, mode = FILES[name]
    if uid == 0:
        return True                                # 모형: 관리자는 검사를 건너뛴다
    if uid == owner:
        bits = mode >> 6                           # 소유자이면 소유자 칸만 본다
    elif group in groups:
        bits = mode >> 3
    else:
        bits = mode
    return bits & 7 & want == want


def run_guest(program):
    real_if = 1                                    # 실제 CPU 의 인터럽트 허용 비트
    vcpu = {"acc": 0, "if": 1, "halted": False}    # VMM 이 관리하는 가상 CPU 상태
    device, traps, direct = [], 0, 0
    for op, *args in program:
        if op in PRIVILEGED:                       # 비특권 모드에서 실행 → 트랩 → VMM 이 흉내 낸다
            traps += 1
            if op in ("cli", "sti"):
                vcpu["if"] = int(op == "sti")
            elif op == "out":
                device.append(args)
            else:
                vcpu["halted"] = True
            print(f"  트랩   {op:4} → VMM 에뮬레이션, 가상 IF={vcpu['if']}, 실제 IF={real_if}")
        else:                                      # 일반 명령은 그대로 실행
            direct += 1
            vcpu["acc"] = args[0] if op == "mov" else vcpu["acc"] + args[0]
            print(f"  직접   {op:4} → acc={vcpu['acc']}")
    return vcpu, device, traps, direct, real_if


print("권한 검사")
verdicts = []
for user, name, want in CHECKS:
    verdicts.append(allowed(user, name, want))
    letter = {READ: 'r', WRITE: 'w', EXEC: 'x'}[want]
    print(f"  {user:6} {name:9} {FILES[name][2]:03o} {letter} → {'허용' if verdicts[-1] else '거부'}")
print("게스트 커널 실행")
vcpu, device, traps, direct, real_if = run_guest(GUEST)
print("트랩", traps, "회, 직접 실행", direct, "회, 가상 장치 기록", device)
assert verdicts == [True, True, False, False, True, False, True, False, True]
assert (traps, direct, vcpu["acc"], real_if) == (4, 3, 9, 1) and vcpu["halted"] and device == [[0x3F8, "A"]]
print("PASS 권한 검사 9건(허용 5, 거부 4)과 트랩 4회·직접 실행 3회")
