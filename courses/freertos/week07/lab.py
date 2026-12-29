# 7주차: 지연 인터럽트 처리 — xHigherPriorityTaskWoken 과 portYIELD_FROM_ISR 이 응답 지연에 주는 영향
TICK_US = 1000                 # 틱 주기 1 ms
ISR_US, SWITCH_US = 20, 10     # ISR 실행 시간, 문맥 전환 시간(모형 값)
TASK_PRIO = {"핸들러": 3, "배경": 1, "제어": 4}
IRQ_TIMES = [100, 400, 750, 970]        # 틱 안에서 인터럽트가 걸린 시각(us)
pdFALSE, pdTRUE = 0, 1

MAX_SYSCALL_PRIO = 5           # configMAX_SYSCALL_INTERRUPT_PRIORITY 의 우선순위 수준(Cortex-M: 작을수록 높다)
IRQ_PRIO = {"과전류 차단": 1, "엔코더": 4, "UART 수신": 5, "버튼": 7}


def send_from_isr(queue, item, running):
    """xQueueSendFromISR 모형: 기다리던 핸들러를 준비 상태로 만들고, 깨어난 태스크가 더 높으면 pdTRUE."""
    queue.append(item)
    return pdTRUE if TASK_PRIO["핸들러"] > TASK_PRIO[running] else pdFALSE


def latency(irq_at, running, use_yield):
    queue = []
    woken = pdFALSE                                    # 반드시 pdFALSE 로 초기화
    woken = send_from_isr(queue, "키", running)
    isr_end = irq_at + ISR_US
    if not woken:
        return woken, None                             # 실행 중인 태스크가 더 높다: 그 태스크가 블록할 때까지 기다림
    if use_yield:                                      # portYIELD_FROM_ISR(woken): ISR 이 끝나면 곧바로 핸들러로
        return woken, isr_end + SWITCH_US - irq_at
    next_tick = (isr_end // TICK_US + 1) * TICK_US     # 요청하지 않으면 다음 틱 인터럽트에서야 전환
    return woken, next_tick + SWITCH_US - irq_at


print("인터럽트 시각(us)  woken  yield 함  yield 안 함   (핸들러 시작까지 us, 실행 중: 배경)")
with_yield, without = [], []
for at in IRQ_TIMES:
    woken, fast = latency(at, "배경", True)
    _, slow = latency(at, "배경", False)
    with_yield.append(fast); without.append(slow)
    print(f"{at:>12} {woken:>9} {fast:>9} {slow:>11}")
print(f"최악: yield 함 {max(with_yield)} us, 안 함 {max(without)} us (틱 주기 {TICK_US} us 에 가깝다)")
print("실행 중인 태스크가 '제어'(우선순위 4)일 때:", latency(100, "제어", True))

print("인터럽트      수준  FromISR API 호출")
allowed = {}
for name, level in IRQ_PRIO.items():
    allowed[name] = level >= MAX_SYSCALL_PRIO          # 숫자가 같거나 큰(논리적으로 낮은) 인터럽트만 허용
    print(f"  {name:<10} {level:>3}   {'가능' if allowed[name] else '금지 — 커널이 막지 않는 인터럽트'}")

assert with_yield == [30, 30, 30, 30] and without == [910, 610, 260, 40]
assert latency(100, "제어", True) == (pdFALSE, None)
assert [name for name, ok in allowed.items() if ok] == ["UART 수신", "버튼"]
print("PASS yield 요청 시 지연 30 us 고정, 요청하지 않으면 최대 910 us(다음 틱까지)")
