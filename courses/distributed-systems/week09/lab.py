# 9주차 · Raft 리더 선출: 임기(term), 투표, 무작위 선거 타임아웃을 사건 목록으로 모의 실행한다
import heapq
from random import Random

N, SEED = 5, 6
T_MIN, T_MAX = 150, 300          # 선거 타임아웃 범위(ms). 노드마다 이 안에서 무작위로 고른다
HEARTBEAT, DELAY = 50, (5, 25)   # 리더의 하트비트 간격, 메시지 하나의 전달 지연 범위(ms)
CRASH_AT, END = 400, 1400        # 그때의 리더를 멈추는 시각, 모의 실행을 끝내는 시각

rng = Random(SEED)
events, counter = [], 0
node = [dict(id=i, term=0, voted=None, role="follower", votes=0, timer=0, alive=True, leader=None) for i in range(N)]
leaders, candidates, tally = {}, {}, {}

def push(time, kind, target, data=None):
    global counter
    counter += 1
    heapq.heappush(events, (time, counter, kind, target, data))

def send(time, kind, target, data):                     # 메시지마다 지연이 다르다
    push(time + rng.randint(*DELAY), kind, target, data)

def reset_timer(n, now):                                 # 타이머를 새로 건다. 예전 타이머는 번호가 달라 무시된다
    n["timer"] += 1
    push(now + rng.randint(T_MIN, T_MAX), "timeout", n["id"], n["timer"])

def see_term(n, term):                                   # 더 큰 임기를 보면 팔로워로 내려가고 투표권을 되찾는다
    if term > n["term"]:
        n.update(term=term, voted=None, role="follower")

for n in node:
    reset_timer(n, 0)
push(CRASH_AT, "crash", 0)
while events:
    time, _, kind, i, data = heapq.heappop(events)
    if time > END:
        break
    n = node[i]
    if kind == "crash":
        n = next((x for x in node if x["role"] == "leader"), None)
        if n is None:                                    # 아직 리더가 없으면 조금 뒤에 다시 시도
            push(time + 100, "crash", 0)
            continue
        n["alive"] = False
        print(f"{time:>5} ms  S{n['id']} 고장 (임기 {n['term']} 의 리더)")
    elif not n["alive"]:
        continue
    elif kind == "timeout" and data == n["timer"] and n["role"] != "leader":
        n.update(term=n["term"] + 1, role="candidate", voted=i, votes=1)     # 임기를 올리고 자신에게 투표
        candidates.setdefault(n["term"], []).append(i)
        tally[(n["term"], i)] = 1
        print(f"{time:>5} ms  S{i} 타임아웃 → 임기 {n['term']} 의 후보")
        reset_timer(n, time)
        for j in range(N):
            if j != i:
                send(time, "request_vote", j, (n["term"], i))
    elif kind == "request_vote":
        term, c = data
        see_term(n, term)
        grant = term == n["term"] and n["voted"] in (None, c)                # 한 임기에 한 표, 먼저 온 후보에게
        if grant:
            n["voted"] = c
            reset_timer(n, time)
        print(f"{time:>5} ms    S{i} → S{c} 임기 {term} 투표 {'승낙' if grant else '거절'}")
        send(time, "vote", c, (n["term"], grant))
    elif kind == "vote":
        term, grant = data
        see_term(n, term)
        if n["role"] != "follower" and term == n["term"] and grant:
            n["votes"] += 1
            tally[(term, i)] = n["votes"]
            if n["votes"] == N // 2 + 1:                                      # 과반수(5대 중 3표)
                n["role"] = "leader"
                leaders.setdefault(term, []).append(i)
                print(f"{time:>5} ms  S{i} 가 임기 {term} 의 리더 (과반 {n['votes']}표)")
                push(time, "beat", i, term)
    elif kind == "beat" and n["role"] == "leader" and n["term"] == data:
        for j in range(N):
            if j != i:
                send(time, "append", j, (data, i))                           # 빈 AppendEntries = 하트비트
        push(time + HEARTBEAT, "beat", i, data)
    elif kind == "append" and data[0] >= n["term"]:
        see_term(n, data[0])
        n.update(role="follower", leader=data[1])
        reset_timer(n, time)

print("\n임기  후보(득표)              리더")
for term in sorted(candidates):
    votes = ", ".join(f"S{c} {tally[(term, c)]}표" for c in candidates[term])
    print(f" {term}    {votes:<24} {('S%d' % leaders[term][0]) if term in leaders else '없음 (과반 득표자 없음)'}")
alive = [n for n in node if n["alive"]]
final = max(leaders, default=0)
assert final, "끝날 때까지 리더가 뽑히지 않았다 (선거 타임아웃 범위가 너무 좁지 않은가)"
assert all(len(v) == 1 for v in leaders.values())        # 선거 안전성: 한 임기에 리더는 많아야 하나
assert all(sum(v for (t, _), v in tally.items() if t == term) <= N for term in candidates)   # 한 임기에 한 노드는 한 표
assert all(n["term"] == final and (n["leader"] == leaders[final][0] or n["role"] == "leader") for n in alive)
print(f"PASS 임기마다 리더는 많아야 하나이고, 살아 있는 {len(alive)}대가 임기 {final} 의 리더 S{leaders[final][0]} 에 합의했다")
