# 6주차: 길이가 정해진 큐 — 블로킹 송신·수신, 깨어나는 순서, 우선순위와 큐 점유율
QUEUE_LEN = 3
FOREVER = -1                                   # portMAX_DELAY 에 해당


class Task:
    def __init__(self, name, prio, steps):
        self.name, self.prio, self.steps = name, prio, list(steps)
        self.ready, self.got, self.failed = True, [], 0


def wake(waiters):
    if waiters:                                # 우선순위가 가장 높은 태스크, 같으면 가장 오래 기다린 태스크
        best = max(waiters, key=lambda t: t.prio)
        waiters.remove(best)
        best.ready = True


def run(tasks, length=QUEUE_LEN, show=False):
    queue, send_wait, recv_wait, peak = [], [], [], 0
    while True:
        ready = [t for t in tasks if t.ready and t.steps]
        if not ready:
            return peak
        task = max(ready, key=lambda t: t.prio)          # 준비 상태 중 최고 우선순위가 실행된다
        op, note = task.steps[0], ""
        if op[0] == "send" and len(queue) < length:
            queue.append(op[1]); task.steps.pop(0); wake(recv_wait)
        elif op[0] == "send" and op[2] == 0:
            task.steps.pop(0); task.failed += 1; note = "errQUEUE_FULL"
        elif op[0] == "recv" and queue:
            task.got.append(queue.pop(0)); task.steps.pop(0); wake(send_wait)
        else:                                            # 블록: 대기 리스트에 들어가고 CPU 를 내준다
            task.ready = False
            (send_wait if op[0] == "send" else recv_wait).append(task)
            note = "블록"
        peak = max(peak, len(queue))
        if show:
            print(f"  {task.name:<6} {op[0]} {op[1] if op[0] == 'send' else '':<3} 큐={queue!s:<12} {note}")


def pair(prod_prio, cons_prio, show=False):
    prod = Task("생산자", prod_prio, [("send", v, FOREVER) for v in range(1, 7)])
    cons = Task("소비자", cons_prio, [("recv",)] * 6)
    return run([prod, cons], show=show), cons.got


print("생산자 우선순위 2 > 소비자 1")
peak_high, got_high = pair(2, 1, show=True)
peak_low, got_low = pair(1, 2)
print(f"큐에 쌓인 최대 개수: 생산자가 높을 때 {peak_high}, 소비자가 높을 때 {peak_low}")

receivers = [Task("R낮음", 1, [("recv",)]), Task("R높음a", 2, [("recv",)]), Task("R높음b", 2, [("recv",)])]
run(receivers + [Task("송신", 0, [("send", v, FOREVER) for v in (10, 20, 30)])])
print("빈 큐에서 기다린 수신자가 받은 값:", {t.name: t.got for t in receivers})

hasty = Task("급한송신", 1, [("send", v, 0) for v in range(4)])
run([hasty])
print("블로킹 시간 0 으로 4개 송신 → 실패 횟수:", hasty.failed)

assert (peak_high, peak_low) == (3, 1) and got_high == got_low == [1, 2, 3, 4, 5, 6]
assert [t.got for t in receivers] == [[30], [10], [20]]
assert hasty.failed == 1
print("PASS FIFO 순서 유지, 점유 최대 3 대 1, 깨어나는 순서는 우선순위 → 대기 시간")
