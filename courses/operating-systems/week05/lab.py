# 5주차 실습: 다단계 피드백 큐(MLFQ)와 보폭(stride) 스케줄링
JOBS = [("A", 0, 10), ("B", 3, 2), ("C", 6, 1)]     # (이름, 도착, 실행 시간)
QUANTA = [1, 2, 4]                                  # 큐 0(최고 우선순위)부터의 시간 할당량
BOOST = 0                                           # 0 이 아니면 그 주기마다 모두 큐 0 으로
TICKETS = {"A": 100, "B": 50, "C": 250}
STRIDE_BASE = 10000


def mlfq(jobs, quanta, boost):
    queues = [[] for _ in quanta]
    remaining = {n: b for n, _, b in jobs}
    used = dict.fromkeys(remaining, 0)                            # 현재 큐에서 쓴 시간
    finish, chart, levels, t = {}, "", "", 0
    while len(finish) < len(jobs):
        queues[0] += [n for n, a, _ in jobs if a == t]            # 새 작업은 최고 큐로
        if boost and t and t % boost == 0:                        # 주기적으로 모두 최고 큐로
            queues = [sum(queues, [])] + [[] for _ in quanta[1:]]
            used = dict.fromkeys(used, 0)
        level = next((i for i, q in enumerate(queues) if q), None)
        t += 1
        if level is None:
            chart, levels = chart + "-", levels + "-"
            continue
        name = queues[level][0]                                   # 가장 높은 큐의 맨 앞 작업
        chart, levels = chart + name, levels + str(level)
        remaining[name] -= 1
        used[name] += 1
        if remaining[name] == 0:
            queues[level].pop(0)
            finish[name] = t
        elif used[name] == quanta[level]:                         # 할당량을 다 쓰면 한 단계 강등
            queues[level].pop(0)
            used[name] = 0
            queues[min(level + 1, len(quanta) - 1)].append(name)
    return chart, levels, finish


def stride(tickets, rounds):
    step = {n: STRIDE_BASE // k for n, k in tickets.items()}
    passes = dict.fromkeys(tickets, 0)
    order = ""
    for _ in range(rounds):
        name = min(passes, key=lambda n: (passes[n], n))          # pass 가 가장 작은 작업
        passes[name] += step[name]
        order += name
    return step, order


chart, levels, finish = mlfq(JOBS, QUANTA, BOOST)
print("MLFQ 간트:", chart)
print("큐 번호  :", levels)
print("완료 시각:", finish)
step, order = stride(TICKETS, 16)
print("보폭:", step)
print("stride 순서:", order, {n: order.count(n) for n in TICKETS})
assert chart == "AAABBACAAAAAA" and finish == {"B": 5, "C": 7, "A": 13}
assert step == {"A": 100, "B": 200, "C": 40}
assert [order.count(n) for n in "ABC"] == [4, 2, 10]              # 표 비율 2 : 1 : 5
print("PASS MLFQ 에서 B·C 가 A 보다 먼저 끝나고, stride 16회가 4:2:10 으로 나뉜다")
