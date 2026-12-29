# 6주차: 순차 스캔과 인덱스 스캔의 비용을 계산해 싼 경로를 고른다 (상수 이름은 플래너 GUC)
seq_page_cost, random_page_cost = 1.0, 4.0
cpu_tuple_cost, cpu_index_tuple_cost, cpu_operator_cost = 0.01, 0.005, 0.0025
PAGES, TUPLES, INDEX_PAGES = 1000, 100_000, 300      # 테이블 1000쪽·10만 행, 인덱스 리프 300쪽
SELECTIVITIES = [0.0001, 0.001, 0.005, 0.01, 0.05, 0.2, 1.0]

def cost_seqscan(sel):
    # 모든 페이지를 차례로 읽고, 모든 튜플에 조건(연산자 1개)을 평가한다. 선택도와 무관하다.
    return PAGES * seq_page_cost + TUPLES * (cpu_tuple_cost + cpu_operator_cost)

def cost_index(sel, rpc=None):
    # 단순화: 상관도 0, 캐시 효과 없음. 맞는 튜플마다 힙 페이지 하나를 임의 접근으로 읽는다.
    rpc = random_page_cost if rpc is None else rpc
    rows = sel * TUPLES
    index_io = max(1.0, sel * INDEX_PAGES) * rpc
    index_cpu = rows * (cpu_index_tuple_cost + cpu_operator_cost)
    heap_io = min(rows, PAGES) * rpc           # 읽는 힙 페이지는 테이블 크기를 넘지 않는다
    heap_cpu = rows * cpu_tuple_cost
    return index_io + index_cpu + heap_io + heap_cpu

def choose(sel, rpc=None):   # add_path 가 하는 일의 가장 단순한 꼴: 총비용이 싼 경로만 남긴다
    seq, idx = cost_seqscan(sel), cost_index(sel, rpc)
    return ("IndexScan" if idx < seq else "SeqScan"), seq, idx

print("선택도    예상 행   SeqScan 비용  IndexScan 비용  선택")
picks = []
for sel in SELECTIVITIES:
    path, seq, idx = choose(sel)
    picks.append(path)
    print(f"{sel:7.4f} {sel * TUPLES:9.0f} {seq:13.2f} {idx:15.2f}  {path}")

def crossover(rpc):          # 인덱스가 더 싼 가장 큰 선택도를 0.0001 단위로 찾는다
    best = 0.0
    for step in range(1, 10001):
        if choose(step / 10000, rpc)[0] == "IndexScan":
            best = step / 10000
    return best

c40, c11 = crossover(4.0), crossover(1.1)
print(f"교차점: random_page_cost=4.0 → 선택도 {c40:.4f} 까지 인덱스 · 1.1 → {c11:.4f} 까지 인덱스")
assert cost_seqscan(0.5) == 2250.0
assert abs(cost_index(0.001) - 405.75) < 1e-9
assert picks == ["IndexScan"] * 3 + ["SeqScan"] * 4
assert c40 < c11
print(f"PASS SeqScan 2250.00 고정, 선택도 0.001 에서 IndexScan 405.75, 교차점 {c40:.4f} → {c11:.4f}")
