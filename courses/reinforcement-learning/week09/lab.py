# 9주차 · 모형 기반 학습과 계획: Dyna-Q, 우선순위 쓸기, 틀린 모형
import heapq
import random

MAZE = ["...G..", "#####.", "......", "..S..."]        # 벽 줄의 통로는 오른쪽 끝 하나
BLOCKED = ["...G..", ".#####", "......", "..S..."]     # 오른쪽 통로가 막히고 왼쪽이 열린다
SHORTCUT = ["...G..", "##.##.", "......", "..S..."]    # 가운데에 지름길이 하나 더 열린다
START, GOAL = (3, 2), (0, 3)
GAMMA, ALPHA, EPS, THETA = 0.9, 0.5, 0.1, 1e-4
PLANS, EPISODES, SEEDS = (0, 5, 30), 12, range(6)

def world(maze):                                # (s, a) → (보상, 다음 상태). 벽이나 바깥이면 제자리
    free = {(r, c) for r, row in enumerate(maze) for c, ch in enumerate(row) if ch != "#"}
    table = {}
    for r, c in sorted(free - {GOAL}):
        for a, (dr, dc) in enumerate([(-1, 0), (0, 1), (1, 0), (0, -1)]):       # 위, 오른쪽, 아래, 왼쪽
            s2 = (r + dr, c + dc) if (r + dr, c + dc) in free else (r, c)
            table[(r, c), a] = (1.0 if s2 == GOAL else 0.0, s2)
    return table

def zeros():
    return {(r, c): [0.0] * 4 for r in range(4) for c in range(6)}

def target(q, model, s, a):                     # 모형이 말하는 한 걸음 앞 목표값
    r, s2 = model[s, a]
    return r + GAMMA * max(q[s2])

def exact(model):                               # 가치 반복: Q* 와 그때까지의 갱신 횟수
    q, n, change = zeros(), 0, 1.0
    while change > 1e-12:
        change = 0.0
        for s, a in model:
            new = target(q, model, s, a)
            change, q[s][a], n = max(change, abs(new - q[s][a])), new, n + 1
    return q, n

def dyna(env, n, seed):
    rng, q, model, steps = random.Random(seed), zeros(), {}, []
    for episode in range(EPISODES):
        s, count = START, 0
        while s != GOAL:
            best = [a for a in range(4) if q[s][a] == max(q[s])]
            a = rng.randrange(4) if rng.random() < EPS else rng.choice(best)
            model[s, a] = env[s, a]                                     # 실제로 한 걸음, 모형에 기록
            q[s][a] += ALPHA * (target(q, model, s, a) - q[s][a])       # 실제 경험으로 학습
            for ps, pa in rng.choices(list(model), k=n) if n else []:   # 모형으로 계획 n번
                q[ps][pa] += ALPHA * (target(q, model, ps, pa) - q[ps][pa])
            s, count = env[s, a][1], count + 1
        steps.append(count)
    return steps, max(q[START])

def sweep_priority(model):                      # 많이 바뀔 쌍부터 갱신하고 그 앞 상태로 거슬러 간다
    q, n, heap = zeros(), 0, [(-r, s, a) for (s, a), (r, _) in model.items() if r > THETA]
    while heap:
        _, s, a = heapq.heappop(heap)
        q[s][a], n = target(q, model, s, a), n + 1
        for (ps, pa), (_, s2) in model.items():
            gap = abs(target(q, model, ps, pa) - q[ps][pa])
            if s2 == s and gap > THETA and all(h[1:] != (ps, pa) for h in heap):
                heapq.heappush(heap, (-gap, ps, pa))
    return n, q

def follow(env, q):                             # q 의 탐욕 정책을 실제 미로에서 따라간 걸음 수
    s, n = START, 0
    while s != GOAL and n < 50:
        s, n = env[s, q[s].index(max(q[s]))][1], n + 1
    return n if s == GOAL else None

real = world(MAZE)
q_star, swept = exact(real)
short, v_star, total, value, result = follow(real, q_star), max(q_star[START]), {}, {}, {}
print(f"최단 경로 {short}걸음, V*(S) = {v_star:.4f}")
print("계획 n | 에피소드 1, 2, 3, 6, 12 의 평균 걸음 수  | 2~12 합계 | V(S)")
for n in PLANS:
    runs = [dyna(real, n, seed) for seed in SEEDS]
    mean = [sum(r[0][e] for r in runs) / len(runs) for e in range(EPISODES)]
    total[n], value[n] = sum(mean[1:]), sum(r[1] for r in runs) / len(runs)
    print(f"{n:6d} | " + " ".join(f"{mean[e]:7.1f}" for e in (0, 1, 2, 5, 11)) + f" | {total[n]:8.1f} | {value[n]:.4f}")
count, q_prio = sweep_priority(real)
print(f"Q* 를 얻기까지 갱신 횟수: 순서대로 훑기 {swept}, 우선순위 쓸기 {count} (쌍 {len(real)}개)")
for name, maze in (("막힘", BLOCKED), ("지름길", SHORTCUT)):    # 계획은 옛 모형으로, 실행은 새 미로에서
    result[name] = follow(world(maze), q_star), follow(world(maze), exact(world(maze))[0])
    print(f"미로가 바뀜({name}): 옛 모형의 계획 {result[name][0]}걸음, 새 모형의 계획 {result[name][1]}걸음")

assert abs(v_star - GAMMA ** (short - 1)) < 1e-12
assert max(total[5], total[30]) < total[0] / 2 and abs(value[30] - v_star) < 0.02
assert max(abs(q_prio[s][a] - q_star[s][a]) for s, a in real) < 1e-9 and count < swept / 3
assert result["막힘"][0] is None and result["지름길"][0] == short > result["지름길"][1]
print(f"PASS 계획 30번이면 둘째 에피소드부터의 걸음 합계가 {total[0]:.0f} 에서 {total[30]:.0f} 로 줄고, 틀린 모형의 계획은 막히거나 돌아간다")
