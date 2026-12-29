# 12주차 · 이벤트 루프 모형(제너레이터 + 가짜 시계)과 재시도하는 작업 큐·워커
import heapq

N_REQUESTS, PAY_SECONDS = 10, 2

def pay(kind):                                       # 2초 걸리는 가짜 결제 호출
    yield (kind, PAY_SECONDS)                        # "await": await asyncio.sleep(2) / "block": time.sleep(2)
    return "결제 완료"

def run_sync(n):                                     # 한 번에 하나씩: 앞 요청이 끝나야 다음을 받는다
    return sum(PAY_SECONDS for _ in range(n))

def run_loop(tasks):                                 # 이벤트 루프: 기다리는 동안 다른 작업을 진행한다
    clock, finished = 0, []
    heap = [(0, i, task) for i, task in enumerate(tasks)]      # (깨어날 시각, 번호, 작업)
    while heap:
        wake, i, task = heapq.heappop(heap)
        clock = max(clock, wake)
        try:
            kind, seconds = next(task)
            if kind == "block":                      # 막는 호출: 루프 전체가 그동안 멈춘다
                clock += seconds
                heapq.heappush(heap, (clock, i, task))
            else:                                    # await: 깨어날 시각만 예약하고 제어를 돌려준다
                heapq.heappush(heap, (clock + seconds, i, task))
        except StopIteration:
            finished.append((i, clock))
    return clock, finished

sync_total = run_sync(N_REQUESTS)
async_total, finished = run_loop([pay("await") for _ in range(N_REQUESTS)])
blocked_total, _ = run_loop([pay("block") for _ in range(N_REQUESTS)])
mixed_total, mixed = run_loop([pay("block")] + [pay("await") for _ in range(N_REQUESTS - 1)])
print(f"동시 요청 {N_REQUESTS}개, 결제 한 번 {PAY_SECONDS}초")
print(f"  동기 처리                : {sync_total}초")
print(f"  async + await            : {async_total}초  (요청별 완료 시각 {sorted({t for _, t in finished})})")
print(f"  async 안에서 막는 호출   : {blocked_total}초")
print(f"  막는 호출 1개 + await 9개: {mixed_total}초")

# 작업 큐와 워커: 응답은 바로 보내고, 메일은 워커가 나중에 보낸다. 실패하면 간격을 늘려 다시 시도한다
FAILS = {"mail-2": 2, "mail-3": 99}                  # 작업별로 처음 몇 번 실패하는가 (메일 서버 장애 모형)
MAX_ATTEMPTS, SEND_SECONDS = 4, 1                    # 첫 시도 1번 + 재시도 3번

def reserve(queue, n):                               # API 쪽: 큐에 넣고 바로 201 을 돌려준다
    queue.append((0, f"mail-{n}", 1))                # (실행 가능 시각, 작업, 시도 번호)
    return 201

def work(queue):
    clock, sent, dead, log = 0, [], [], []
    while queue:
        queue.sort()
        ready, job, attempt = queue.pop(0)
        clock = max(clock, ready) + SEND_SECONDS
        if attempt > FAILS.get(job, 0):
            sent.append(job)
            log.append((clock, job, attempt, "성공"))
        elif attempt < MAX_ATTEMPTS:
            delay = 2 ** (attempt - 1)               # 1, 2, 4초: 지수 백오프
            queue.append((clock + delay, job, attempt + 1))
            log.append((clock, job, attempt, f"실패 -> {delay}초 뒤 재시도"))
        else:
            dead.append(job)
            log.append((clock, job, attempt, "실패 -> 포기(실패 보관함)"))
    return sent, dead, log

queue = []
responses = [reserve(queue, n) for n in (1, 2, 3)]
print(f"\n응답 {responses} 을 먼저 보냈다. 큐 길이 {len(queue)}")
sent, dead, log = work(queue)
print("시각 작업    시도 결과")
for clock, job, attempt, outcome in log:
    print(f"{clock:>3}  {job}  {attempt}   {outcome}")

assert (sync_total, async_total, blocked_total, mixed_total) == (20, 2, 20, 4)
assert sent == ["mail-1", "mail-2"] and dead == ["mail-3"] and len(log) == 8
assert [a for _, j, a, _ in log if j == "mail-2"] == [1, 2, 3] and log[-1][0] == 13
print("PASS 동기 20초, 비동기 2초, 막는 호출이 섞이면 4초; mail-2 는 3번째에 성공, mail-3 은 4번 실패 후 포기")
