# 14주차 · 부하 분산 정책(라운드 로빈, 최소 연결)과 목표 추적 오토스케일링
from math import ceil

SERVERS = 3
# 요청 (도착 시각, 처리 시간): 1틱마다 하나씩 오고, 세 번째마다 오래 걸리는 요청이 섞여 있다
REQUESTS = [(t, 12 if t % 3 == 0 else 2) for t in range(30)]

def simulate(policy):
    active = [[] for _ in range(SERVERS)]                # 서버별로 처리 중인 요청의 종료 시각
    assigned, work, peak, turn = [0] * SERVERS, [0] * SERVERS, [0] * SERVERS, 0
    for now, duration in REQUESTS:
        for s in range(SERVERS):
            active[s] = [end for end in active[s] if end > now]      # 끝난 연결을 정리
        if policy == "round_robin":
            target, turn = turn % SERVERS, turn + 1
        else:                                            # least_connections: 지금 연결이 가장 적은 서버
            target = min(range(SERVERS), key=lambda s: (len(active[s]), s))
        active[target].append(now + duration)
        assigned[target] += 1
        work[target] += duration
        peak[target] = max(peak[target], len(active[target]))
    return assigned, work, peak

print(f"요청 {len(REQUESTS)}개, 서버 {SERVERS}대")
print("정책                 서버별 요청 수   서버별 작업량(틱)    서버별 최대 동시 연결")
result = {}
for policy in ("round_robin", "least_connections"):
    result[policy] = simulate(policy)
    assigned, work, peak = result[policy]
    print(f"{policy:<18}  {str(assigned):<14}  {str(work):<18}  {peak}")

# 오토스케일링: 원하는 대수 = ceil(현재 대수 × 현재 지표 / 목표 지표), MIN~MAX 로 자른다
TARGET_CPU, MIN_REPLICAS, MAX_REPLICAS = 60, 2, 10
LOAD = [100, 100, 240, 480, 480, 900, 300, 120, 120]     # 구간마다 들어오는 총 부하 (서버 1대가 100%일 때 100)
replicas, trace = 2, []
print(f"\n구간  부하   대수  평균 CPU%   다음 대수   (목표 {TARGET_CPU}%, {MIN_REPLICAS}~{MAX_REPLICAS}대)")
for step, load in enumerate(LOAD):
    cpu = load / replicas
    desired = min(MAX_REPLICAS, max(MIN_REPLICAS, ceil(replicas * cpu / TARGET_CPU)))
    trace.append((replicas, round(cpu), desired))
    print(f" {step}    {load:>4}   {replicas:>2}    {cpu:>6.1f}      {desired:>2}{'   과부하' if cpu > 100 else ''}")
    replicas = desired

rr, lc = result["round_robin"], result["least_connections"]
assert rr[0] == [10, 10, 10] and rr[1] == [120, 20, 20]  # 요청 수는 같아도 작업량은 한 서버에 몰린다
assert max(lc[2]) < max(rr[2]) and max(lc[1]) - min(lc[1]) < max(rr[1]) - min(rr[1])
assert [d for _, _, d in trace] == [2, 2, 4, 8, 8, 10, 5, 2, 2]
assert sum(cpu > 100 for _, cpu, _ in trace) == 3
print(f"PASS 라운드 로빈은 최대 동시 연결 {max(rr[2])}, 최소 연결은 {max(lc[2])} / 오토스케일러는 부하 900에서 상한 10대에 닿는다")
