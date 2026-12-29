# 8주차 · 중간 복습: 손으로 푼 답(ANSWERS)을 작은 모형으로 다시 계산해 채점한다
ANSWERS = {                       # 먼저 손으로 풀고 여기에 적는다. 지금 값은 모범 답이다
    "1 램포트 시각": [1, 2, 1, 3, 4, 5],
    "2 벡터 비교": ["앞", "동시", "뒤"],
    "3 일관된 절단": [True, False],
    "4 실행 횟수": (3, 1),
    "5 정족수": (4, 3),
    "6 불리 메시지": (5, 18),
}

# 1) 두 프로세스의 사건 여섯 개: (프로세스, 종류, 메시지)
EVENTS = [(0, "local", None), (0, "send", "m1"), (1, "local", None), (1, "recv", "m1"), (1, "send", "m2"), (0, "recv", "m2")]
clock, carried, stamps = [0, 0], {}, []
for p, kind, msg in EVENTS:
    if kind == "recv":
        clock[p] = max(clock[p], carried[msg])
    clock[p] += 1
    if kind == "send":
        carried[msg] = clock[p]
    stamps.append(clock[p])

# 2) 벡터 시계 쌍의 관계
def relation(x, y):
    le, ge = all(a <= b for a, b in zip(x, y)), all(a >= b for a, b in zip(x, y))
    return "같음" if le and ge else "앞" if le else "뒤" if ge else "동시"
PAIRS = [((2, 1, 0), (3, 1, 0)), ((2, 1, 0), (1, 2, 0)), ((2, 4, 1), (2, 3, 1))]
relations = [relation(x, y) for x, y in PAIRS]

# 3) 절단(cut): 프로세스 i 가 기록한 시점의 벡터 시계가 cut[i]. 모든 i, j 에 대해 cut[i][i] >= cut[j][i] 이면 일관됨
def consistent(cut):
    return all(cut[i][i] >= cut[j][i] for i in range(len(cut)) for j in range(len(cut)))
CUTS = [[(2, 0, 0), (2, 3, 0), (0, 0, 1)], [(1, 0, 0), (2, 3, 0), (0, 0, 1)]]
cuts = [consistent(c) for c in CUTS]

# 4) 응답이 두 번 사라지고 세 번째에 도착한 호출: 멱등 키가 없을 때와 있을 때 서버가 실행한 횟수
def executions(reply_losses, dedup):
    done, seen = 0, set()
    for _ in range(reply_losses + 1):
        if not (dedup and "key" in seen):
            done += 1
            seen.add("key")
    return done
executed = (executions(2, False), executions(2, True))

# 5) N=7: 쓰기끼리도 겹치게 하는 가장 작은 W, 그 W 에서 쓰기가 견디는 고장 수
N = 7
w_min = min(w for w in range(1, N + 1) if 2 * w > N)
quorum = (w_min, N - w_min)

# 6) 불리: 노드 1~7 중 6, 7 이 고장, 3번이 시작. 새 리더와 메시지 총수
nodes, crashed, starter = range(1, 8), {6, 7}, 3
alive = [p for p in nodes if p not in crashed]
runners = [p for p in alive if p >= starter]             # 선거를 시작하게 되는 노드
election = sum(len([q for q in nodes if q > p]) for p in runners)
ok = sum(len([q for q in runners if q > p]) for p in runners)
bully = (max(alive), election + ok + len(nodes) - 1)

truth = {"1 램포트 시각": stamps, "2 벡터 비교": relations, "3 일관된 절단": cuts,
         "4 실행 횟수": executed, "5 정족수": quorum, "6 불리 메시지": bully}
score = 0
print("문제             낸 답                         계산한 답                     채점")
for name, expected in truth.items():
    right = ANSWERS[name] == expected
    score += right
    print(f"{name:<12} {str(ANSWERS[name]):<28} {str(expected):<28} {'맞음' if right else '틀림'}")
print(f"불리 메시지 내역: ELECTION {election}, OK {ok}, COORDINATOR {len(nodes) - 1}")
print(f"점수 {score}/{len(truth)}")

assert stamps == [1, 2, 1, 3, 4, 5] and relations == ["앞", "동시", "뒤"] and cuts == [True, False]
assert executed == (3, 1) and quorum == (4, 3) and bully == (5, 18)
assert score == len(truth), "ANSWERS 에 틀린 답이 있다"
print("PASS 복습 문제 6개의 답이 모형의 계산과 모두 일치한다")
