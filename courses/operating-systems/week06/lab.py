# 6주차 실습: 끼어들기(interleaving) 탐색기
# 실제 스레드 없이, 두 스레드의 명령이 섞이는 모든 순서를 깊이 우선으로 따라간다.
NO_LOCK = ["load", "add", "store"]                                   # counter = counter + 1
NAIVE = ["test", "set", "load", "add", "store", "clear"]             # 검사와 설정이 따로
TAS = ["tas", "load", "add", "store", "clear"]                       # 검사와 설정이 한 번에


def explore(program, threads=2):
    outcomes, traces = {}, {}

    def enabled(op, flag):
        return flag == 0 if op in ("test", "tas") else True          # 잠겨 있으면 기다린다

    def step(pcs, regs, counter, flag, trace):
        choices = [i for i in range(threads)
                   if pcs[i] < len(program) and enabled(program[pcs[i]], flag)]
        if not choices:
            assert all(pc == len(program) for pc in pcs), "교착"
            outcomes[counter] = outcomes.get(counter, 0) + 1
            traces.setdefault(counter, trace)
            return
        for i in choices:
            op = program[pcs[i]]
            r, c, f = list(regs), counter, flag
            if op == "load":
                r[i] = c
            elif op == "add":
                r[i] += 1
            elif op == "store":
                c = r[i]
            elif op in ("set", "tas"):
                f = 1
            elif op == "clear":
                f = 0
            nxt = list(pcs)
            nxt[i] += 1
            step(nxt, r, c, f, trace + "ABCD"[i])

    step([0] * threads, [0] * threads, 0, 0, "")
    return outcomes, traces


table = {}
for name, program in (("락 없음", NO_LOCK), ("검사 후 설정", NAIVE), ("test-and-set", TAS)):
    outcomes, traces = explore(program)
    table[name] = outcomes
    total = sum(outcomes.values())
    print(f"{name:13} 실행 순서 {total:3}가지, 최종 counter 별 개수 {dict(sorted(outcomes.items()))}")
    if 1 in traces:
        print(f"{'':13} counter=1 이 되는 순서의 예: {traces[1]}")

assert table["락 없음"] == {2: 2, 1: 18}            # 20가지 중 2가지만 옳다
assert 1 in table["검사 후 설정"]                   # 상호 배제가 깨진다
assert set(table["test-and-set"]) == {2}           # 모든 순서에서 2
print("PASS 락 없음 20가지 중 18가지가 갱신 손실, test-and-set 은 모든 순서에서 2")
