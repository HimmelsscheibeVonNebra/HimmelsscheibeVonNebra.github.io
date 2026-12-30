# 16주차 · 암달의 법칙, 코어마다 드는 비용, 같은 캐시 라인을 다투는 쓰기
from itertools import permutations
from math import isclose, sqrt

P, C = 0.8, 0.002                        # 병렬 비율, 코어를 하나 늘릴 때 더 드는 시간의 비율
CORES = (1, 2, 4, 8, 16, 32, 64)
WRITES, LINE_BYTES = 10, 64              # 코어마다 쓰는 횟수, 캐시 라인 크기
LAYOUTS = {"붙여 놓음": (0, 8), "띄워 놓음": (0, 64)}   # 두 코어가 쓰는 변수의 주소


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def speedup(p, n, c=0.0):                # 1코어 시간을 1 로 둔다
    return 1 / ((1 - p) + p / n + c * (n - 1))


def divide_work(p, n, units=6400):       # 검산: 일을 단위로 쪼개 코어에 돌아가며 나눠 주고 가장 늦은 코어를 기다린다
    serial, load = round(units * (1 - p)), [0] * n
    for unit in range(units - serial):
        load[unit % n] += 1
    return units / (serial + max(load))


def ownership(addresses, writes, show=0):   # 두 코어가 번갈아 쓴다. 라인을 소유하지 않았으면 가져온다
    owner, moves = {}, 0
    for turn in range(2 * writes):
        core = turn % 2
        line = addresses[core] // LINE_BYTES
        before = owner.get(line)
        moves += before != core
        owner[line] = core
        if turn < show:
            action = "이미 소유" if before == core else "새로 얻음" if before is None else f"코어 {before} 에서 뺏어 옴"
            print(f"  쓰기 {turn + 1}: 코어 {core} 라인 {line}  {action}")
    return moves


def increments():                        # 두 코어의 읽기·더하기·쓰기를 가능한 모든 순서로 섞는다
    results = set()
    for order in set(permutations([0, 0, 0, 1, 1, 1])):
        memory, register, step = 0, [0, 0], [0, 0]
        for core in order:
            if step[core] == 0: register[core] = memory
            elif step[core] == 1: register[core] += 1
            else: memory = register[core]
            step[core] += 1
        results.add(memory)
    return results


check(isclose(1 / ((1 - .8) + .8 / 4), 2.5), True)   # 판서 예제
check(isclose(1 / (1 - .8), 5), True)
print(f"병렬 비율 {P}, 상한 {1 / (1 - P):.2f}배")
print("코어   순차 시간  병렬 시간   향상률   상한 대비   비용 c 포함")
for n in CORES:
    s = speedup(P, n)
    print(f"{n:4d} {1 - P:10.3f} {P / n:10.4f} {s:8.2f} {s * (1 - P):10.0%} {speedup(P, n, C):12.2f}")
    assert abs(s - divide_work(P, n)) < 0.02 * s and s < 1 / (1 - P)
best = max(range(1, 401), key=lambda n: speedup(P, n, C))
print(f"비용 c={C} 이면 {best}코어가 최적: {speedup(P, best, C):.2f}배, {2 * best}코어는 {speedup(P, 2 * best, C):.2f}배")
assert abs(best - sqrt(P / C)) <= 1, "식 √(p/c) 와 전수 탐색이 다르다"
scaled = (1 - P) + P * 4                 # 4코어에서 잰 비율이 P 라면 1코어로는 이만큼 걸린다
print(f"4코어 실행의 {P:.0%}가 병렬이었다면 향상률 {scaled:.2f}배 (1코어 기준 병렬 비율 {P * 4 / scaled:.3f})")
assert isclose(speedup(P * 4 / scaled, 4), scaled)
moves = {}
for name, addresses in LAYOUTS.items():
    print(f"변수를 {name} {addresses}")
    moves[name] = ownership(addresses, WRITES, show=4)
    print(f"  쓰기 {2 * WRITES}번에 소유권 이동 {moves[name]}번")
print(f"두 코어가 같은 변수를 1씩 늘린 결과로 가능한 값: {sorted(increments())}")
assert moves == {"붙여 놓음": 2 * WRITES, "띄워 놓음": 2}, "변수 배치와 소유권 이동 횟수가 예상과 다르다"
assert increments() == {1, 2}
print(f"PASS 4코어 {speedup(P, 4):.2f}배, 상한 {1 / (1 - P):.2f}배, 소유권 이동 {moves['붙여 놓음']}번과 {moves['띄워 놓음']}번")
