# 9주차: 우선순위 역전 — 우선순위 상속이 없을 때(바이너리 세마포어)와 있을 때(뮤텍스)
# 대본: "." = 1틱 실행, "L" = 잠금 take, "U" = 잠금 give.   (이름, 우선순위, 도착 틱, 대본)
M_WORK = 5
def task_set(m_work=M_WORK):
    return [("L", 1, 0, "L....U."), ("H", 3, 1, ".L..U"), ("M", 2, 2, "." * m_work)]


def simulate(tasks, inherit):
    base = {n: p for n, p, _, _ in tasks}
    eff, arrive = dict(base), {n: a for n, _, a, _ in tasks}
    script = {n: list(s) for n, _, _, s in tasks}
    owner, blocked, trace, tick, wait = None, {}, "", 0, {}
    while any(script.values()):
        while True:                                   # 틱 시작: 잠금 연산은 시간이 들지 않는다고 본다
            ready = [n for n in script if arrive[n] <= tick and script[n] and n not in blocked]
            current = max(ready, key=lambda n: eff[n]) if ready else None
            if current is None or script[current][0] == ".":
                break
            if script[current][0] == "U":
                script[current].pop(0)
                owner, eff[current] = None, base[current]          # 상속받은 우선순위를 되돌린다
                for name, since in blocked.items():
                    wait[name] = tick - since
                blocked = {}
            elif owner is None:
                script[current].pop(0)
                owner = current
            else:
                blocked[current] = tick                            # 잠금이 풀릴 때까지 블록
                if inherit:
                    eff[owner] = max(eff[owner], eff[current])     # 소유자가 대기자의 우선순위를 물려받는다
        if current:
            script[current].pop(0)
        trace += current or "-"
        tick += 1
    return trace, wait.get("H", 0)


def deadlock(order_a, order_b):
    """두 태스크가 뮤텍스 두 개를 번갈아 하나씩 take 한다.  서로 기다리게 되면 True."""
    held, pos, orders = {}, [0, 0], [order_a, order_b]
    for step in range(8):
        i = step % 2
        if pos[i] < 2 and orders[i][pos[i]] not in held:
            held[orders[i][pos[i]]] = i
            pos[i] += 1
    return pos != [2, 2] and all(p < 2 for p in pos)


plain, wait_plain = simulate(task_set(), inherit=False)
mutex, wait_mutex = simulate(task_set(), inherit=True)
print("틱              ", "".join(str(t % 10) for t in range(len(plain))))
print("상속 없음       ", plain, f" H 대기 {wait_plain}틱")
print("우선순위 상속   ", mutex, f" H 대기 {wait_mutex}틱")
print("M 의 실행 길이  상속 없음  상속 있음   (H 가 잠금을 기다린 틱)")
rows = {}
for m_work in (0, 5, 10, 20):
    rows[m_work] = (simulate(task_set(m_work), False)[1], simulate(task_set(m_work), True)[1])
    print(f"{m_work:>10} {rows[m_work][0]:>10} {rows[m_work][1]:>10}")
print("잠금 순서 (A,B)·(B,A) → 데드락:", deadlock("AB", "BA"), "/ 둘 다 (A,B) → 데드락:", deadlock("AB", "AB"))

assert plain == "LHMMMMMLLLHHL" and mutex == "LHLLLHHMMMMML"
assert (wait_plain, wait_mutex) == (8, 3)
assert rows[20] == (23, 3) and rows[0] == (3, 3)
assert deadlock("AB", "BA") and not deadlock("AB", "AB")
print("PASS 상속이 없으면 H 의 대기는 3 + M 의 길이(8틱), 상속이 있으면 L 의 임계 구역 3틱으로 묶인다")
