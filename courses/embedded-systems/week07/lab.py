# 7주차: 인터럽트 우선순위와 선점, 인터럽트를 막은 구간이 지연에 주는 영향
# (이름, 우선순위, 요청 시각, 핸들러 실행 시간).  Cortex-M 처럼 숫자가 작을수록 우선순위가 높다.  단위는 us
IRQS = [("U", 2, 5, 6), ("T", 1, 8, 3), ("B", 3, 9, 2)]     # U = UART, T = 타이머, B = 버튼
END = 22
MASK = (2, 9)              # main 이 인터럽트를 막아 둔 구간 [시작, 끝)


def simulate(irqs, mask=None):
    prio = {n: p for n, p, _, _ in irqs}
    pending, stack, left, trace, start, finish = [], [], {}, "", {}, {}
    for t in range(END):
        for name, _, arrive, run in irqs:
            if arrive == t:
                pending.append(name)                       # 요청이 오면 대기(pending) 상태가 된다
                left[name] = run
        masked = mask is not None and mask[0] <= t < mask[1]
        if pending and not masked:
            best = min(pending, key=lambda n: prio[n])
            if not stack or prio[best] < prio[stack[-1]]:  # 실행 중인 핸들러보다 높아야 선점한다
                pending.remove(best)
                stack.append(best)
                start[best] = t
        if stack:
            current = stack[-1]
            left[current] -= 1
            if left[current] == 0:
                stack.pop()                                # 핸들러가 끝나면 밀려났던 쪽으로 돌아간다
                finish[current] = t + 1
        else:
            current = "m"                                  # main
        trace += current
    arrive = {n: a for n, _, a, _ in irqs}
    latency = {n: start[n] - arrive[n] for n in start}
    response = {n: finish[n] - arrive[n] for n in finish}
    return trace, latency, response


open_trace, open_lat, open_resp = simulate(IRQS)
mask_trace, mask_lat, mask_resp = simulate(IRQS, MASK)
print("시각(us)        ", "".join(str(t % 10) for t in range(END)))
print("인터럽트 허용   ", open_trace)
print("2~9 us 동안 금지", mask_trace)
print("IRQ  우선순위  지연(허용)  응답(허용)  지연(금지)  응답(금지)")
for name, prio, _, _ in IRQS:
    print(f" {name}  {prio:>6} {open_lat[name]:>10} {open_resp[name]:>10} {mask_lat[name]:>10} {mask_resp[name]:>10}")
print("지연 = 요청에서 핸들러 시작까지, 응답 = 요청에서 핸들러 끝까지")

assert open_trace == "mmmmmUUUTTTUUUBBmmmmmm" and mask_trace == "mmmmmmmmmTTTUUUUUUBBmm"
assert open_lat == {"U": 0, "T": 0, "B": 5} and open_resp == {"U": 9, "T": 3, "B": 7}
assert mask_lat == {"T": 1, "U": 7, "B": 9} and mask_resp == {"T": 4, "U": 13, "B": 11}
print("PASS T 는 U 를 선점해 지연 0, B 는 5 us 를 기다린다.  7 us 를 막으면 U 의 지연이 0 → 7 us 가 된다")
