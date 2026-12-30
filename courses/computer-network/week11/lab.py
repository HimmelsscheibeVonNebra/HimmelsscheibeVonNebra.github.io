# 11주차 · 최저 비용 경로, 거리 벡터의 무한 세기, 멀티캐스트 복제
A_D, A_B, B_D = 8, 2, 3                   # 판서 예제의 링크 비용
RECEIVERS = {"C": "ABC", "D": "ABD"}      # 멀티캐스트 수신자와 A 에서 오는 경로
EDGES = {"AB": 2, "AC": 5, "BC": 1, "BD": 6, "CD": 2, "DE": 1, "CE": 6}   # 이론 교안 확인 문제 1
INFINITY, POISON = 16, False              # 도달 불가로 약속한 값, 포이즌 리버스 사용 여부
FAR = float("inf")
A_C = FAR                                 # 무한 세기 망에서 A-C 직접 링크의 비용 (없으면 FAR)


def choose_path(direct, first_hop, second_hop):
    return min((direct, "A-D"), (first_hop + second_hop, "A-B-D"))


best, name = choose_path(A_D, A_B, B_D)
print(f"A→D 직접 {A_D}, B 경유 {A_B}+{B_D}={A_B + B_D} → 선택 {name}, 비용 {best}")
deliveries = [{(path[i], path[i + 1]) for i in range(len(path) - 1)} for path in RECEIVERS.values()]
unicast, tree = sum(map(len, deliveries)), set().union(*deliveries)
print(f"수신자 {list(RECEIVERS)}: 유니캐스트 링크 {unicast}번, 멀티캐스트 {len(tree)}번 {sorted(a + b for a, b in tree)}")
for node in sorted({a for a, _ in tree}):
    children = sorted(b for a, b in tree if a == node)
    print(f"  {node} → {', '.join(children)}" + (f"  (여기서 {len(children)}개로 복제)" if len(children) > 1 else ""))

nodes = sorted(set("".join(EDGES)))
cost = {}
for pair, value in EDGES.items():
    cost[pair[0], pair[1]] = cost[pair[1], pair[0]] = value


def dijkstra(source):
    dist, before, done = {n: FAR for n in nodes} | {source: 0}, {}, []
    while len(done) < len(nodes):
        u = min((n for n in nodes if n not in done), key=lambda n: dist[n])
        done.append(u)
        for v in nodes:
            if (u, v) in cost and v not in done and dist[u] + cost[u, v] < dist[v]:
                dist[v], before[v] = dist[u] + cost[u, v], u
        print(f"  {u} 확정 ({dist[u]})  추정: " + " ".join(f"{n}={'∞' if dist[n] == FAR else dist[n]}" for n in nodes))
    return dist, before


def distance_vector(target):              # 모든 노드가 동시에 이웃의 값으로 갱신한다
    history = [dist := {n: 0 if n == target else FAR for n in nodes}]
    for _ in range(len(nodes) - 1):
        dist = {n: 0 if n == target else min(cost[n, v] + dist[v] for v in nodes if (n, v) in cost) for n in nodes}
        history.append(dist)
    return history


print("\n링크 상태: A 에서 Dijkstra")
dist, before = dijkstra("A")
path = "E"
while path[0] in before:
    path = before[path[0]] + path
print(f"  A→E 경로 {'-'.join(path)}, 비용 {dist['E']}")
history = distance_vector("E")
print("거리 벡터: 목적지 E 까지 A 의 값 " + " → ".join("∞" if h["A"] == FAR else str(h["A"]) for h in history))
assert history[-1]["A"] == dist["E"]      # 서로 다른 두 알고리즘의 답이 같다


def count_up():                           # A-B-C 한 줄에서 B-C 가 끊긴 뒤 B 부터 번갈아 갱신
    a, b, via_b, log, quiet = 2, 1, True, [], 0
    while quiet < 2:                      # 둘 다 값이 그대로이면 멈춘다
        old = a, b
        if len(log) % 2 == 0:             # 포이즌이면 A 는 다음 홉인 B 에게 무한대를 알린다
            b = min(INFINITY, 1 + (INFINITY if POISON and via_b else a))
        else:
            a, via_b = min(INFINITY, A_C, 1 + b), 1 + b < A_C
        log.append(("A", a) if len(log) % 2 else ("B", b))
        quiet = quiet + 1 if (a, b) == old else 0
    return log[:-2]


log = count_up()
print(f"\nB-C 단절 뒤 C 까지의 거리 (무한대 {INFINITY}, 포이즌 {'사용' if POISON else '없음'}, 처음 B=1 A=2)")
print("  " + " ".join(f"{n}={v}" for n, v in log) + f"  → 갱신 {len(log)}번")
assert POISON or A_C < FAR or len(log) == INFINITY - 1     # 3 부터 1 씩 올라 무한대에 닿는다

assert choose_path(8, 2, 3) == (5, "A-B-D") and choose_path(8, 2, 9) == (8, "A-D")
assert len(set.union({("A", "B"), ("B", "C")}, {("A", "B"), ("B", "D")})) == 3
print("PASS 최소 비용 경로와 공유 링크 복제, 두 라우팅 알고리즘의 일치를 확인했다")
