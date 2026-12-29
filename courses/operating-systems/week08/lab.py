# 8주차 실습(중간 복습): CPU 와 입출력을 오가는 프로세스를 RR 로 돌리는 통합 모형
from math import comb

QUANTUM = 2
PROCESSES = {"A": [3, 2, 2], "B": [2, 4, 1], "C": [2]}    # CPU, 입출력, CPU, ... 길이


def simulate(processes, quantum):
    bursts = {n: list(b) for n, b in processes.items()}
    ready, blocked = list(processes), {}                   # blocked: 이름 → 입출력 완료 시각
    finish, rows, running, used = {}, [], None, 0
    t = busy = switches = 0
    while len(finish) < len(processes):
        for n in sorted(n for n, due in blocked.items() if due == t):
            del blocked[n]                                 # 입출력 완료: BLOCKED → READY
            ready.append(n)
        if running and used == quantum:                    # 할당량 소진: RUNNING → READY
            ready.append(running)
            running = None
        if running is None and ready:
            running, used = ready.pop(0), 0                # READY → RUNNING
            switches += 1
        rows.append((t, running or "-", "".join(ready) or "-", "".join(sorted(blocked)) or "-"))
        t += 1
        if running:
            busy += 1
            used += 1
            bursts[running][0] -= 1
            if bursts[running][0] == 0:
                bursts[running].pop(0)
                if bursts[running]:
                    blocked[running] = t + bursts[running].pop(0)   # RUNNING → BLOCKED
                else:
                    finish[running] = t                             # RUNNING → TERMINATED
                running = None
    return rows, finish, busy, t, switches


rows, finish, busy, total, switches = simulate(PROCESSES, QUANTUM)
print("시각 실행 준비 대기")
for t, run, ready, blocked in rows:
    print(f"{t:4} {run:^4} {ready:^4} {blocked:^4}")
print("완료 시각:", finish, "| CPU 사용률:", f"{busy}/{total}", "| dispatch:", switches, "회")
print("3단계 스레드 둘의 끼어들기 수:", comb(6, 3))
assert busy == sum(b for p in PROCESSES.values() for b in p[::2]) == 10
assert finish == {"C": 6, "B": 9, "A": 11} and total == 11 and switches == 6
assert comb(6, 3) == 20
print("PASS 완료 시각 C=6, B=9, A=11, CPU 사용률 10/11")
