# 4주차 실습: FCFS, SJF, SRTF, RR 스케줄러와 간트 차트
JOBS = [("A", 0, 8), ("B", 1, 4), ("C", 2, 9), ("D", 3, 5)]    # (이름, 도착, 실행 시간)
QUANTUM = 2


def simulate(policy, jobs, quantum=QUANTUM):
    remaining = {n: b for n, _, b in jobs}
    arrival = {n: a for n, a, _ in jobs}
    burst = dict(remaining)
    queue, first, finish, timeline = [], {}, {}, []
    current, used, t = None, 0, 0
    while len(finish) < len(jobs):
        queue += [n for n, a, _ in jobs if a == t]              # 도착한 작업이 먼저 줄을 선다
        if current and policy == "RR" and used == quantum:
            queue.append(current)                               # 시간 할당량을 다 쓰면 줄 맨 뒤로
            current = None
        if current and policy == "SRTF":
            queue.append(current)                               # 매 시각 다시 비교한다
            current = None
        if current is None and queue:
            if policy == "SJF":
                queue.sort(key=lambda n: (burst[n], arrival[n]))
            elif policy == "SRTF":
                queue.sort(key=lambda n: (remaining[n], arrival[n]))
            current, used = queue.pop(0), 0
            first.setdefault(current, t)
        timeline.append(current or "-")
        t += 1
        if current:
            remaining[current] -= 1
            used += 1
            if remaining[current] == 0:
                finish[current] = t
                current = None
    turnaround = sum(finish[n] - arrival[n] for n in finish) / len(jobs)
    response = sum(first[n] - arrival[n] for n in first) / len(jobs)
    return "".join(timeline), finish, turnaround, response


results = {}
print(f"{'정책':5} {'간트 차트(1칸 = 1단위)':28} 평균반환 평균응답")
for policy in ("FCFS", "SJF", "SRTF", "RR"):
    chart, finish, turnaround, response = simulate(policy, JOBS)
    results[policy] = (turnaround, response)
    print(f"{policy:5} {chart:28} {turnaround:7.2f} {response:7.2f}   완료 {finish}")

assert results["FCFS"] == (15.25, 8.75)
assert results["SJF"] == (14.25, 7.75)
assert results["SRTF"] == (13.0, 4.25)
assert results["RR"] == (19.25, 2.0)
assert min(results, key=lambda p: results[p][0]) == "SRTF"      # 평균 반환 시간 최소
assert min(results, key=lambda p: results[p][1]) == "RR"        # 평균 응답 시간 최소
print("PASS 평균 반환 시간 FCFS 15.25, SJF 14.25, SRTF 13.00, RR 19.25")
