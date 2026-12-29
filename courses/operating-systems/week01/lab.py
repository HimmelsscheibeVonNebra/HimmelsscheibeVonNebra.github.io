# 1주차 실습: 시스템 콜과 모드 전환 모형
# 사용자 프로그램은 특권 동작을 직접 하지 못하고, 번호로 커널에 요청한다.
ENOSYS = 38                       # "그런 시스템 콜 없음" 오류 번호
PID = 7
PROGRAM = [                       # 사용자 프로그램: (동작, 인자...)
    ("syscall", 1, "hi\n"),       # 1번 = write
    ("compute", 5),
    ("syscall", 2),               # 2번 = getpid
    ("syscall", 99),              # 표에 없는 번호
    ("privileged", "hlt"),        # 사용자 모드에서 특권 명령
    ("compute", 1),               # 여기까지 오지 못한다
]

console = []


def sys_write(text):
    console.append(text)
    return len(text)


def sys_getpid():
    return PID


SYSCALL_TABLE = {1: sys_write, 2: sys_getpid}


def run(program):
    mode, switches, results = "user", 0, []
    for pc, (op, *args) in enumerate(program):
        if op == "compute":
            print(f"pc={pc} [{mode:6}] 계산 {args[0]}단위")
        elif op == "syscall":
            number, *params = args
            mode, switches = "kernel", switches + 1          # 트랩: 사용자 → 커널
            handler = SYSCALL_TABLE.get(number)
            ret = handler(*params) if handler else -ENOSYS
            print(f"pc={pc} [{mode:6}] 시스템 콜 {number}번 처리, 반환값 {ret}")
            mode, switches = "user", switches + 1            # 복귀: 커널 → 사용자
            results.append(ret)
        elif op == "privileged":
            mode, switches = "kernel", switches + 1          # 보호 예외로 커널 진입
            print(f"pc={pc} [{mode:6}] 보호 예외: 사용자 모드의 {args[0]} → 프로세스 종료")
            return results, switches, pc
    return results, switches, len(program)


results, switches, stopped_at = run(PROGRAM)
print("반환값:", results, "| 모드 전환:", switches, "회 | 멈춘 위치: pc =", stopped_at)
assert results == [3, 7, -ENOSYS]
assert switches == 2 * 3 + 1          # 시스템 콜마다 왕복 2회, 예외는 돌아오지 않는다
assert stopped_at == 4 and console == ["hi\n"]
print("PASS 시스템 콜 3회의 반환값 [3, 7, -38]과 모드 전환 7회")
