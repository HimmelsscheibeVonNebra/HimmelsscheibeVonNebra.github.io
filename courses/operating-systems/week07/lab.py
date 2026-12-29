# 7주차 실습: 세마포어로 만든 유한 버퍼(생산자·소비자)의 모든 상태 탐색
BUFFER_SIZE = 1
ITEMS = 2                                         # 생산자와 소비자가 각각 반복하는 횟수
GOOD = {"producer": ["P empty", "P mutex", "put", "V mutex", "V full"],
        "consumer": ["P full", "P mutex", "get", "V mutex", "V empty"]}
BAD = {"producer": ["P mutex", "P empty", "put", "V mutex", "V full"],     # 순서를 바꿨다
       "consumer": ["P mutex", "P full", "get", "V mutex", "V empty"]}


def explore(code):
    programs = [code["producer"] * ITEMS, code["consumer"] * ITEMS]
    start = ((0, 0), (("empty", BUFFER_SIZE), ("full", 0), ("mutex", 1)), 0)
    seen, stack, deadlocks, finished, max_count = {start}, [start], [], 0, 0
    while stack:
        pcs, sems, count = stack.pop()
        sem = dict(sems)
        assert 0 <= count <= BUFFER_SIZE, "버퍼 범위를 벗어났다"
        max_count = max(max_count, count)
        moves = 0
        for i, program in enumerate(programs):
            if pcs[i] == len(program):
                continue
            op, _, arg = program[pcs[i]].partition(" ")
            if op == "P" and sem[arg] == 0:
                continue                           # 값이 0 이면 잠든다(모형: 실행 불가)
            nsem, ncount = dict(sem), count
            if op == "P":
                nsem[arg] -= 1
            elif op == "V":
                nsem[arg] += 1
            else:
                ncount += 1 if op == "put" else -1
            npcs = tuple(pc + (j == i) for j, pc in enumerate(pcs))
            state = (npcs, tuple(nsem.items()), ncount)
            moves += 1
            if state not in seen:
                seen.add(state)
                stack.append(state)
        if moves == 0:
            if all(pc == len(p) for pc, p in zip(pcs, programs)):
                finished += 1
            else:
                deadlocks.append((pcs, sem))
    return len(seen), finished, sorted(deadlocks, key=lambda d: d[0]), max_count


report = {}
for name, code in (("올바른 순서", GOOD), ("바뀐 순서", BAD)):
    states, finished, deadlocks, max_count = explore(code)
    report[name] = (states, finished, len(deadlocks))
    print(f"{name}: 도달 상태 {states}개, 정상 종료 상태 {finished}개, 교착 상태 {len(deadlocks)}개, 버퍼 최대 {max_count}")
    for pcs, sem in deadlocks:
        print(f"   교착: 생산자 pc={pcs[0]}, 소비자 pc={pcs[1]}, 세마포어 {sem}")

assert report["올바른 순서"][1:] == (1, 0)
assert report["바뀐 순서"][2] > 0
print(f"PASS 올바른 순서는 교착 0개, 바뀐 순서는 교착 {report['바뀐 순서'][2]}개")
