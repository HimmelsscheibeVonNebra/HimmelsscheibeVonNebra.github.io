# 12주차 · 해시 테이블: 체이닝, 선형 조사와 삭제 표시, 적재율 실험
M = 7                               # 작은 표의 크기
KEYS = [10, 17, 24]                 # 모두 3번 칸으로 가는 키
BIG_M = 1021                        # 적재율 실험용 표 크기
LOADS = (0.25, 0.5, 0.75, 0.9)
EMPTY, TOMB = "빈칸", "지워짐"

def chain_put(table, key):          # 같은 키가 이미 있는지 먼저 본다
    bucket = table[key % len(table)]
    if key not in bucket:
        bucket.append(key)
def chain_get(table, key):          # (찾았는가, 원래 키와 비교한 횟수)
    bucket = table[key % len(table)]
    return (True, bucket.index(key) + 1) if key in bucket else (False, len(bucket))

def linear_find(table, key):        # (키가 있는 칸 또는 넣을 칸, 찾았는가, 조사한 칸 수)
    m, first_tomb = len(table), None
    for n in range(m):
        i = (key + n) % m
        if table[i] == key:
            return i, True, n + 1
        if table[i] == TOMB and first_tomb is None:
            first_tomb = i          # 지워진 칸은 기억만 하고 계속 간다
        if table[i] == EMPTY:
            return (i if first_tomb is None else first_tomb), False, n + 1
    return first_tomb, False, m

def linear_put(table, key):
    i, found, _ = linear_find(table, key)
    table[i] = key
def linear_erase(table, key, mark=TOMB):
    i, found, _ = linear_find(table, key)
    if found:
        table[i] = mark

print(f"키 {KEYS}: 표 크기 {M} 에서 위치 {[k % M for k in KEYS]}, 표 크기 11 에서 위치 {[k % 11 for k in KEYS]}")
chain, table = [[] for _ in range(M)], [EMPTY] * M
for k in KEYS:
    chain_put(chain, k)
    linear_put(table, k)
print(f"체이닝 3번 칸 {chain[3]}, 17 탐색 {chain_get(chain, 17)}")
print(f"선형 조사 표 {table}")
assert chain[3] == KEYS and chain_get(chain, 17) == (True, 2) and table[3:6] == KEYS
wrong = table[:]
linear_erase(wrong, 17, mark=EMPTY)                 # 잘못된 삭제: 그냥 비운다
linear_erase(table, 17)                             # 올바른 삭제: 지워짐 표시
print(f"17 을 빈칸으로 지우면 24 탐색 {linear_find(wrong, 24)[1:]}, 지워짐 표시면 {linear_find(table, 24)[1:]}")
assert not linear_find(wrong, 24)[1] and linear_find(table, 24) == (5, True, 3)
linear_put(table, 24)                               # 이미 있는 키: 지워진 칸에 또 넣지 않는다
linear_put(table, 31)                               # 새 키: 지워진 칸을 다시 쓴다
print(f"24 다시 넣기, 31 넣기 -> {table}")
assert table.count(24) == 1 and table[4] == 31
print("적재율  키 수   체이닝 평균  선형 조사 평균   (근사식 1+a/2, (1+1/(1-a))/2)")
seed, keys, rows = 1, [], []
while len(keys) < int(max(LOADS) * BIG_M):          # 겹치지 않는 키를 선형 합동식으로 만든다
    seed = (seed * 1103515245 + 12345) % 2 ** 31
    if seed not in keys:
        keys.append(seed)
for load in LOADS:
    n = int(load * BIG_M)
    chain, table = [[] for _ in range(BIG_M)], [EMPTY] * BIG_M
    for k in keys[:n]:
        chain_put(chain, k)
        linear_put(table, k)
    c = sum(chain_get(chain, k)[1] for k in keys[:n]) / n
    p = sum(linear_find(table, k)[2] for k in keys[:n]) / n
    rows.append((c, p))
    print(f"{load:>5} {n:>6} {c:>11.2f} {p:>13.2f}      ({1 + load / 2:.2f}, {(1 + 1 / (1 - load)) / 2:.2f})")
assert rows == sorted(rows) and all(p >= c for c, p in rows) and rows[-1][1] > 2 * rows[0][1]
print(f"PASS 충돌 3개 처리, 삭제 표시 뒤에도 24 탐색, 적재율 0.9 에서 평균 조사 {rows[-1][0]:.2f} 대 {rows[-1][1]:.2f}")
