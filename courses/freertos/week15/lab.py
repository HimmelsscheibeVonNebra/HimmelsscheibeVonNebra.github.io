# 15주차: 비율 단조(RM) 스케줄 가능성 — 이용률 한계와 응답 시간 분석(RTA), 틱 시뮬레이션으로 검산
import math

MOTOR = [("제어", 1, 5), ("감시", 3, 20), ("텔레메트리", 12, 50)]     # (이름, 최악 실행 시간 C, 주기 T) ms, 데드라인 = 주기
BLOCKING = {"제어": 5, "감시": 5}        # 텔레메트리가 뮤텍스를 쥐고 출력하는 5 ms 가 더하는 블로킹 항
OTHERS = {"한계 밖이지만 가능": [("t1", 1, 4), ("t2", 2, 6), ("t3", 3, 12)], "U<1 인데 불가능": [("t1", 2, 5), ("t2", 4, 7)]}


def utilisation(tasks):
    return sum(c / t for _, c, t in tasks)


def bound(n):
    return n * (2 ** (1 / n) - 1)


def rta(tasks, blocking=None):
    """tasks 는 우선순위가 높은 순.  R = C + B + Σ ceil(R / Tj)·Cj 를 값이 멈출 때까지 반복한다."""
    result = {}
    for i, (name, c, t) in enumerate(tasks):
        b = (blocking or {}).get(name, 0)
        steps = [c + b]
        while True:
            nxt = c + b + sum(math.ceil(steps[-1] / tj) * cj for _, cj, tj in tasks[:i])
            if nxt == steps[-1]:
                break
            steps.append(nxt)
            if nxt > t:
                break                                   # 데드라인을 넘었다
        result[name] = (steps, steps[-1] <= t)
    return result


def measure(tasks):
    """모든 태스크가 0 에 함께 도착하는 최악 조건에서 1 ms 단위로 돌려 최대 응답 시간을 잰다."""
    horizon = math.lcm(*(t for _, _, t in tasks))
    left, released, worst = [0] * len(tasks), [0] * len(tasks), [0] * len(tasks)
    for now in range(horizon):
        for i, (_, c, t) in enumerate(tasks):
            if now % t == 0:
                left[i], released[i] = left[i] + c, now
        running = next((i for i, rest in enumerate(left) if rest), None)     # 가장 높은 우선순위
        if running is not None:
            left[running] -= 1
            if left[running] == 0:
                worst[running] = max(worst[running], now + 1 - released[running])
    return worst


def report(title, tasks, blocking=None):
    u, analysis = utilisation(tasks), rta(tasks, blocking)
    print(f"{title}: U = {u:.3f}, 한계 {bound(len(tasks)):.3f} → {'통과' if u <= bound(len(tasks)) else '판정 보류'}")
    for name, c, t in tasks:
        steps, ok = analysis[name]
        print(f"  {name:<6} C={c:>2} T={t:>2}  R: {' → '.join(map(str, steps))}  {'지킴' if ok else '놓침'}")
    return {name: steps[-1] for name, (steps, _) in analysis.items()}, all(ok for _, ok in analysis.values())


rm, rm_ok = report("RM 순서", MOTOR)
print("  시뮬레이션으로 잰 최대 응답 시간:", measure(MOTOR))
blocked, blocked_ok = report("블로킹 5 ms 추가", MOTOR, BLOCKING)
wrong, wrong_ok = report("우선순위를 거꾸로", MOTOR[::-1])
other = {title: report(title, tasks) for title, tasks in OTHERS.items()}

assert list(rm.values()) == [1, 4, 19] == measure(MOTOR) and rm_ok
assert blocked["제어"] == 6 and blocked["감시"] == 10 and not blocked_ok
assert wrong["제어"] == 16 and not wrong_ok
assert other["한계 밖이지만 가능"] == ({"t1": 1, "t2": 3, "t3": 10}, True) and not other["U<1 인데 불가능"][1]
print("PASS 모터 제어기 R = 1·4·19 ms(시뮬레이션과 일치), 블로킹 5 ms 면 제어 6 ms > 5 ms 로 놓침")
