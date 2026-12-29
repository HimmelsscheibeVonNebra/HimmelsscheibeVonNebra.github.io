# 12주차 · 부하율, 정적 해싱의 한계, 확장 해싱, 선형 해싱
CAP = 2                             # 버킷 페이지 하나에 들어가는 항목 수
KEYS = [8, 3, 5, 12, 6, 1, 10, 15, 7, 9]

# 확장 해싱: 디렉터리는 키의 아래쪽 비트(전역 깊이만큼)로 버킷을 가리킨다
class Bucket:
    def __init__(self, depth):
        self.depth, self.keys = depth, []           # depth = 지역 깊이

global_depth, directory = 1, [Bucket(1), Bucket(1)]

def ext_insert(key):
    global global_depth, directory
    while True:
        bucket = directory[key % (1 << global_depth)]
        if len(bucket.keys) < CAP:
            bucket.keys.append(key)
            return
        if bucket.depth == global_depth:            # 디렉터리를 두 배로 늘린다
            directory, global_depth = directory + directory, global_depth + 1
        bucket.depth += 1                           # 가득 찬 버킷을 둘로 나눈다
        twin, old = Bucket(bucket.depth), bucket.keys
        high_bit = 1 << (bucket.depth - 1)
        bucket.keys = [k for k in old if not k & high_bit]
        twin.keys = [k for k in old if k & high_bit]
        for i, b in enumerate(directory):
            if b is bucket and i & high_bit:
                directory[i] = twin

print("확장 해싱 (키의 아래쪽 비트 사용)")
for key in KEYS:
    ext_insert(key)
    print(f"  삽입 {key:2d}: 전역 깊이 {global_depth}, 디렉터리 {[b.keys for b in directory]}")
n_buckets = len({id(b) for b in directory})
print(f"  버킷 {n_buckets}개, 지역 깊이 {[b.depth for b in directory]}, 부하율 {len(KEYS) / (n_buckets * CAP):.0%}")
assert global_depth == 3 and n_buckets == 6
assert all(k in directory[k % (1 << global_depth)].keys for k in KEYS)

# 선형 해싱: 넘침이 생길 때마다 next 가 가리키는 버킷을 차례로 나눈다 (분할 시점은 정책이다)
N0, level, nxt, table = 2, 0, 0, [[], []]

def address(key):
    b = key % (N0 << level)
    return b if b >= nxt else key % (N0 << (level + 1))    # 이미 나뉜 버킷은 다음 수준 함수로

def lin_insert(key):
    global level, nxt
    table[address(key)].append(key)
    if len(table[address(key)]) > CAP:              # CAP 을 넘은 항목은 오버플로 페이지에 있다고 본다
        old, table[nxt] = table[nxt], []
        table.append([])
        nxt += 1
        if nxt == N0 << level:
            level, nxt = level + 1, 0
        for k in old:
            table[address(k)].append(k)

print("선형 해싱 (h_i(k) = k mod (2 * 2^i))")
for key in KEYS:
    lin_insert(key)
    print(f"  삽입 {key:2d}: 수준 {level}, next {nxt}, 버킷 {table}")
overflow = sum(max(0, len(b) - CAP) for b in table)
print(f"  버킷 {len(table)}개, 오버플로 항목 {overflow}개, 부하율 {len(KEYS) / (len(table) * CAP):.0%}")
assert all(k in table[address(k)] for k in KEYS) and sorted(sum(table, [])) == sorted(KEYS)
assert (len(table), level, nxt, overflow) == (6, 1, 2, 1)

static = [[k for k in KEYS if k % 2 == b] for b in range(2)]   # 정적 해싱: 버킷 2개 고정
print("정적 해싱 버킷 2개:", static, f"-> 오버플로 항목 {sum(len(b) - CAP for b in static)}개")
print("버킷 순서로 읽은 키:", sum(table, []), "(정렬 순서가 아니다)")
print("PASS 확장 해싱과 선형 해싱의 분할 추적")
