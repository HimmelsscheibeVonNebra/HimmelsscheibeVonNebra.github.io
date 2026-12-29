# 3주차 실습: 스레드와 문맥 교환 모형
# 스레드는 pc 와 레지스터(acc)를 따로 갖고, 같은 프로세스의 스레드는 전역 변수를 공유한다.
QUANTUM = 2                              # 명령 2개마다 교환
THREADS = {                              # 이름: (프로세스, 프로그램)
    "T1": ("P1", [("set", 1), ("addi", 2), ("store", "x"), ("addi", 0),
                  ("load", "y"), ("addi", 1), ("store", "z")]),
    "T2": ("P1", [("set", 10), ("addi", 20), ("store", "y")]),
    "T3": ("P2", [("set", 100), ("store", "x")]),
}


def run(threads, quantum):
    memory = {proc: {} for proc, _ in threads.values()}       # 프로세스별 주소 공간
    tcb = {name: {"pc": 0, "acc": 0} for name in threads}     # 스레드별 저장 영역
    ready = list(threads)
    previous, switches, space_switches = None, 0, 0
    while ready:
        name = ready.pop(0)
        proc, program = threads[name]
        if previous and previous != name:
            switches += 1                                     # 레지스터 저장·복원
            space_switches += threads[previous][0] != proc    # 주소 공간도 바뀌는 경우
        pc, acc = tcb[name]["pc"], tcb[name]["acc"]           # 문맥 복원
        start = pc
        for _ in range(quantum):
            if pc == len(program):
                break
            op, arg = program[pc]
            if op == "set":
                acc = arg
            elif op == "addi":
                acc += arg
            elif op == "store":
                memory[proc][arg] = acc
            elif op == "load":
                acc = memory[proc].get(arg, 0)
            pc += 1
        tcb[name] = {"pc": pc, "acc": acc}                    # 문맥 저장
        print(f"{name}({proc}) pc {start}→{pc} acc={acc:3} | P1={memory['P1']} P2={memory['P2']}")
        if pc < len(program):
            ready.append(name)
        previous = name
    return memory, switches, space_switches


memory, switches, space_switches = run(THREADS, QUANTUM)
print("문맥 교환:", switches, "회, 그중 주소 공간 교환:", space_switches, "회")
assert memory["P1"] == {"x": 3, "y": 30, "z": 31}    # T1 이 T2 가 쓴 y 를 읽었다
assert memory["P2"] == {"x": 100}                    # 다른 프로세스의 x 는 별개
assert (switches, space_switches) == (5, 2)
print("PASS 공유 변수 z=31, 문맥 교환 5회 중 주소 공간 교환 2회")
