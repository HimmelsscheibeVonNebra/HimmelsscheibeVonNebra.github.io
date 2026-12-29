# 2주차 · RPC 의 실행 보장: 재시도 없음, 재시도, 재시도 + 멱등 키 (결정적 모의 실행)
from random import Random

SEED, CALLS, P_LOSS, MAX_TRIES = 1, 200, 0.2, 6
TIMEOUT_MS, BACKOFF = 100, 2           # 첫 타임아웃과 지수 백오프 배수

class Server:
    def __init__(self, dedup):
        self.balance, self.executions, self.dedup, self.saved = 0, 0, dedup, {}
    def deposit(self, key, amount):                      # 멱등이 아닌 연산: 잔액에 더한다
        if self.dedup and key in self.saved:
            return self.saved[key]                       # 같은 키면 저장해 둔 응답을 다시 보낸다
        self.balance += amount
        self.executions += 1
        self.saved[key] = ("ok", self.balance)
        return self.saved[key]

def call(server, rng, key, tries):
    """요청·응답이 각각 P_LOSS 로 사라지는 통신로에서 tries 번까지 시도한다. (응답, 시도 횟수) 반환"""
    for attempt in range(1, tries + 1):
        if rng.random() < P_LOSS:
            continue                                     # 요청 손실: 서버는 아무것도 모른다
        reply = server.deposit(key, 100)
        if rng.random() < P_LOSS:
            continue                                     # 응답 손실: 서버는 이미 실행했다
        return reply, attempt
    return None, tries

def experiment(name, tries, dedup):
    rng, server = Random(SEED), Server(dedup)            # 정책마다 같은 시드에서 다시 시작한다
    replied = attempts = 0
    for i in range(CALLS):
        reply, n = call(server, rng, f"req-{i}", tries)
        replied += reply is not None
        attempts += n
    print(f"{name:<18} {replied:>5} {attempts:>7} {server.executions:>7} {server.balance:>8}")
    return replied, server.executions, server.balance

print(f"입금 100원 × {CALLS}회, 손실 확률 {P_LOSS}, 시드 {SEED}")
print("정책                응답 받음  총 시도  실행 횟수   잔액")
once = experiment("재시도 없음", 1, False)
retry = experiment("재시도", MAX_TRIES, False)
keyed = experiment("재시도 + 멱등 키", MAX_TRIES, True)

# 응답을 하나 잃은 호출 하나를 따라가 본다 (첫 응답만 손실)
class Script:                                            # 정해 둔 순서대로 손실 여부를 돌려준다
    def __init__(self, losses): self.losses = list(losses)
    def random(self): return 0.0 if self.losses.pop(0) else 1.0
print("\n첫 응답만 사라진 호출 하나:")
trace = {}
for dedup in (False, True):
    server = Server(dedup)
    reply, n = call(server, Script([False, True, False, False]), "req-x", MAX_TRIES)
    trace[dedup] = (n, server.executions, reply)
    print(f"  멱등 키 {'있음' if dedup else '없음'}: 시도 {n}회, 서버 실행 {server.executions}회, 응답 {reply}")

waits = [TIMEOUT_MS * BACKOFF ** k for k in range(MAX_TRIES - 1)]
print(f"\n지수 백오프 대기 시간(ms): {waits}  합계 {sum(waits)}")

assert once[1] <= CALLS and once[0] < CALLS              # 최대 한 번: 빠진 것이 있다
assert retry[1] > CALLS and retry[2] > 100 * CALLS       # 최소 한 번: 중복 실행이 있다
assert keyed[0] == CALLS and keyed[1] == CALLS and keyed[2] == 100 * CALLS
assert trace[False] == (2, 2, ("ok", 200)) and trace[True] == (2, 1, ("ok", 100))
assert waits == [100, 200, 400, 800, 1600] and sum(waits) == 3100
print("PASS 재시도만 하면 중복 실행이 생기고, 멱등 키를 더하면 200회 호출이 정확히 200회만 반영된다")
