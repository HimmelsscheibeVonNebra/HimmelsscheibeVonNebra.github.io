# 5주차 · 리더 선출: 불리(bully) 알고리즘과 링 알고리즘의 메시지를 큐로 추적한다
from collections import deque

NODES = [1, 2, 3, 4, 5]          # 번호가 클수록 우선순위가 높다
CRASHED = {5}                    # 고장 난 노드 (지금까지의 리더)
STARTER = 2                      # 리더의 고장을 처음 알아챈 노드

def bully(nodes, crashed, starter, show=False):
    queue, count = deque(), {"ELECTION": 0, "OK": 0, "COORDINATOR": 0}
    started, got_ok, leader = set(), set(), {}
    def send(kind, src, dst):
        count[kind] += 1
        queue.append((kind, src, dst))
        if show:
            print(f"  {kind:<11} {src} → {dst}" + ("   (응답 없음)" if dst in crashed else ""))
    def start(p):
        if p not in started:
            started.add(p)
            for q in nodes:
                if q > p:
                    send("ELECTION", p, q)               # 자기보다 번호가 큰 노드에게 묻는다
    start(starter)
    while True:
        while queue:
            kind, src, dst = queue.popleft()
            if dst in crashed:
                continue                                 # 고장 난 노드는 받지도 답하지도 않는다
            if kind == "ELECTION":
                send("OK", dst, src)                     # "내가 더 높다, 물러나라"
                start(dst)
            elif kind == "OK":
                got_ok.add(dst)
            else:
                leader[dst] = src
        winners = [p for p in started if p not in got_ok and p not in leader]
        if not winners:
            return leader, count
        for p in winners:                                # 타임아웃까지 OK 가 없으면 자신이 리더
            leader[p] = p
            for q in nodes:
                if q != p:
                    send("COORDINATOR", p, q)

def ring(nodes, crashed, starter):
    """ELECTION 이 살아 있는 노드의 번호를 모으며 한 바퀴, COORDINATOR 가 한 바퀴 돈다."""
    alive = [p for p in nodes if p not in crashed]
    i = alive.index(starter)
    order = alive[i:] + alive[:i]                        # 고장 난 다음 노드는 건너뛴다
    collected = []
    for p in order:                                      # 각 노드가 자기 번호를 덧붙여 다음 노드로 넘긴다
        collected.append(p)
    return max(collected), 2 * len(order), order         # 한 바퀴에 len(order) 개씩, 두 바퀴

print(f"불리: 노드 {NODES}, 고장 {sorted(CRASHED)}, 시작 {STARTER}")
leader, count = bully(NODES, CRASHED, STARTER, show=True)
print("결과:", leader, count, "합계", sum(count.values()))

print("\n시작 노드   불리 메시지 수   링 메시지 수   새 리더")
table = {}
for starter in [p for p in NODES if p not in CRASHED]:
    l, c = bully(NODES, CRASHED, starter)
    winner, ring_messages, _ = ring(NODES, CRASHED, starter)
    table[starter] = (sum(c.values()), ring_messages)
    assert set(l.values()) == {winner}
    print(f"   {starter:>3}       {sum(c.values()):>8}       {ring_messages:>8}      {winner:>3}")

alive = [p for p in NODES if p not in CRASHED]
assert all(leader[p] == max(alive) for p in alive)       # 살아 있는 모든 노드가 같은, 가장 큰 번호를 리더로 안다
assert count == {"ELECTION": 6, "OK": 3, "COORDINATOR": 4}
assert table == {1: (20, 8), 2: (13, 8), 3: (8, 8), 4: (5, 8)}
print("PASS 5번이 고장 나면 어느 노드가 시작하든 4번이 리더가 되고, 2번이 시작한 불리 선출은 메시지 13개를 쓴다")
