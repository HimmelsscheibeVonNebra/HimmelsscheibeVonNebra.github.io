# 4주차 · 챈디–램포트 스냅샷: 토큰을 주고받는 세 프로세스에서 일관된 전역 상태를 기록한다
from collections import deque
from random import Random

N, START = 3, 100                                        # 프로세스 수, 처음 가진 토큰
MARKER = "M"
# 정해 둔 실행 순서: ("send", 보내는 쪽, 받는 쪽, 양) / ("snap", 시작 프로세스) / ("deliver", 보내는 쪽, 받는 쪽)
SCRIPT = [("send", 1, 0, 30), ("snap", 0), ("send", 2, 1, 20), ("deliver", 0, 1), ("deliver", 1, 0),
          ("deliver", 1, 0), ("deliver", 2, 1), ("deliver", 0, 2), ("deliver", 1, 2), ("deliver", 2, 0),
          ("deliver", 2, 1)]

class System:
    def __init__(self):
        self.balance = [START] * N
        self.chan = {(s, d): deque() for s in range(N) for d in range(N) if s != d}   # FIFO 채널
        self.recorded = [None] * N                       # 프로세스가 기록한 자기 상태
        self.chan_state, self.recording = {}, set()      # 채널 상태와, 아직 기록 중인 들어오는 채널
        self.log = []
    def record(self, p, skip=None):                      # 자기 상태를 기록하고 마커를 모든 나가는 채널로
        self.recorded[p] = self.balance[p]
        for q in range(N):
            if q != p:
                self.chan[(p, q)].append(MARKER)
                self.chan_state[(q, p)] = []
                if q != skip:
                    self.recording.add((q, p))           # 마커가 올 때까지 이 채널로 오는 것을 적는다
    def step(self, action):
        kind, a, *rest = action
        if kind == "send":
            b, amount = rest
            self.balance[a] -= amount
            self.chan[(a, b)].append(amount)
        elif kind == "snap":
            self.record(a)
        else:
            b = rest[0]
            msg = self.chan[(a, b)].popleft()
            if msg == MARKER:
                if self.recorded[b] is None:
                    self.record(b, skip=a)               # 처음 받은 마커: 그 채널의 상태는 빈 것으로
                self.recording.discard((a, b))           # 이 채널의 기록을 끝낸다
            else:
                self.balance[b] += msg
                if (a, b) in self.recording:
                    self.chan_state[(a, b)].append(msg)  # 기록 뒤, 마커 전에 도착: 채널에 있던 메시지
        self.log.append((action, list(self.balance), list(self.recorded)))
    def done(self):
        return all(r is not None for r in self.recorded) and not self.recording
    def total(self):
        return sum(self.recorded) + sum(sum(v) for v in self.chan_state.values())

s = System()
print("동작                      잔액              기록된 상태")
for action in SCRIPT:
    s.step(action)
    print(f"{str(action):<24} {str(s.balance):<17} {s.recorded}")
in_channels = {f"{a}->{b}": v for (a, b), v in s.chan_state.items() if v}
print("채널 상태(비어 있지 않은 것):", in_channels)
print(f"스냅샷 합계 = {sum(s.recorded)} + {sum(sum(v) for v in s.chan_state.values())} = {s.total()}")

# 마커 없이 읽으면: 채널을 빼먹거나(250), 서로 다른 시각의 잔액을 더해 같은 토큰을 두 번 센다(310)
no_channels = sum(s.recorded)
skewed = START + s.log[4][1][0] + s.log[4][1][2]         # P1 은 맨 처음, P0·P2 는 5번째 동작 뒤에 읽음
print(f"채널을 빼면 {no_channels}, 시각이 어긋난 잔액을 더하면 {skewed} (실제 총량 {N * START})")

# 실행 순서를 난수로 바꿔도 스냅샷 합계는 항상 보존된다
checked = 0
for seed in range(200):
    rng, t, started = Random(seed), System(), False
    while not t.done():
        ready = [("deliver", a, b) for (a, b), q in t.chan.items() if q]
        sends = [("send", a, b, rng.randint(1, 10)) for a in range(N) for b in range(N) if a != b and t.balance[a] > 10]
        choices = ready + sends + ([] if started else [("snap", rng.randrange(N))])
        action = rng.choice(choices)
        started = started or action[0] == "snap"
        t.step(action)
    assert t.total() == N * START
    checked += 1

assert s.done() and s.recorded == [100, 70, 80] and in_channels == {"1->0": [30], "2->1": [20]}
assert s.total() == 300 and (no_channels, skewed) == (250, 310)
print(f"PASS 기록된 상태 100+70+80 과 채널의 30+20 을 더하면 300, 난수 실행 {checked}회에서도 총량이 보존된다")
