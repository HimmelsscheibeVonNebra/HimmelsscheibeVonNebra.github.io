# 8주차: 바이너리 세마포어의 사건 유실과 카운팅 세마포어
EVENTS = [0, 10, 20, 30, 200, 210, 400]     # 버튼 인터럽트가 발생한 시각(ms)
PROCESS_MS = 50                             # 핸들러 태스크가 사건 하나를 처리하는 시간
END = 700


def simulate(max_count, show=False):
    """ISR 은 give, 핸들러 태스크는 take 후 PROCESS_MS 동안 처리한다.  (처리한 수, 유실, 최대 계수)를 돌려준다."""
    count, busy_until, handled, lost, peak = 0, 0, 0, 0, 0     # xSemaphoreCreateBinary 직후 계수는 0(비어 있음)
    for now in range(END):
        if now in EVENTS:
            if count < max_count:
                count += 1                                    # xSemaphoreGiveFromISR 성공
                note = f"give → 계수 {count}"
            else:
                lost += 1                                     # 이미 가득: give 실패, 사건이 합쳐져 사라진다
                note = "give 실패(유실)"
            peak = max(peak, count)
            if show:
                print(f"  {now:>4} ms  인터럽트  {note}")
        if now >= busy_until and count > 0:
            count -= 1                                        # xSemaphoreTake 성공
            handled += 1
            busy_until = now + PROCESS_MS
            if show:
                print(f"  {now:>4} ms  핸들러    take → 계수 {count}, {busy_until} ms 까지 처리")
    return handled, lost, peak


def pool(resources, tasks):
    """자원 풀: 초기 계수가 자원 개수인 카운팅 세마포어.  블로킹 시간 0 으로 take 한 결과."""
    count, results = resources, []
    for _ in range(tasks):
        ok = count > 0
        count -= ok
        results.append(ok)
    return results, count


print("바이너리 세마포어(최대 계수 1)")
binary = simulate(1, show=True)
print("최대 계수  처리  유실  도달한 계수")
table = {}
for cap in (1, 2, 3, 4):
    table[cap] = simulate(cap)
    print(f"{cap:>7} {table[cap][0]:>6} {table[cap][1]:>5} {table[cap][2]:>8}")
needed = min(cap for cap, (_, lost, _) in table.items() if lost == 0)
print("유실이 없어지는 최소 최대 계수:", needed)

taken, left = pool(resources=3, tasks=5)
print("채널 3개를 태스크 5개가 take:", ["성공" if ok else "실패" for ok in taken], "남은 계수", left)

assert binary == (5, 2, 1)
assert table[2][:2] == (6, 1) and table[3][:2] == (7, 0) and needed == 3
assert taken == [True, True, True, False, False] and left == 0
print("PASS 바이너리는 7건 중 2건 유실, 최대 계수 3 이상이면 7건 모두 처리")
