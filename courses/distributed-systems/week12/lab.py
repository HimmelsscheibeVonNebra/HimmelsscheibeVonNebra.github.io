# 12주차 · 파티셔닝: 나머지 연산 배치와 일관된 해싱(가상 노드)에서 노드를 추가할 때 옮겨지는 키를 센다
import hashlib
from bisect import bisect_right
from collections import Counter

KEYS = [f"user-{i}" for i in range(2000)]
NODES = ["A", "B", "C", "D"]
NEW_NODE = "E"
VNODES = [1, 10, 100]            # 노드 하나가 링 위에 갖는 점의 수

def h(text):                                             # 실행할 때마다 같은 값을 내는 해시 (0 ~ 2^32-1)
    return int.from_bytes(hashlib.md5(text.encode()).digest()[:4], "big")

def mod_owner(key, nodes):
    return nodes[h(key) % len(nodes)]

class Ring:
    def __init__(self, nodes, vnodes):
        self.points = sorted((h(f"{n}#{v}"), n) for n in nodes for v in range(vnodes))
        self.hashes = [p for p, _ in self.points]
    def owner(self, key):                                # 키의 해시에서 시계 방향으로 처음 만나는 점의 노드
        i = bisect_right(self.hashes, h(key)) % len(self.points)
        return self.points[i][1]

def moved(before, after):
    return [k for k in KEYS if before(k) != after(k)]

m = moved(lambda k: mod_owner(k, NODES), lambda k: mod_owner(k, NODES + [NEW_NODE]))
mod_moved = len(m)
print(f"키 {len(KEYS)}개, 노드 {NODES} 에 {NEW_NODE} 추가")
print(f"나머지 연산(hash % N): 옮겨진 키 {mod_moved}개 ({mod_moved / len(KEYS):.1%})")

print("\n가상 노드  옮겨진 키   비율    노드별 키 수(추가 전)                 최대/평균")
table = {}
for v in VNODES:
    old, new = Ring(NODES, v), Ring(NODES + [NEW_NODE], v)
    m = moved(old.owner, new.owner)
    assert all(new.owner(k) == NEW_NODE for k in m)      # 옮겨진 키는 모두 새 노드로만 간다
    load = Counter(old.owner(k) for k in KEYS)
    skew = max(load.values()) / (len(KEYS) / len(NODES))
    table[v] = (len(m), round(skew, 2))
    print(f"  {v:>4}     {len(m):>6}    {len(m) / len(KEYS):>5.1%}   {str(dict(sorted(load.items()))):<38} {skew:.2f}")

ring = Ring(NODES, 100)
sample = {k: ring.owner(k) for k in KEYS[:4]}
print("\n키 → 노드 (가상 노드 100):", sample)
ideal = len(KEYS) / (len(NODES) + 1)
print(f"이상적인 이동량 K/(N+1) = {ideal:.0f}개")

assert mod_moved > 0.7 * len(KEYS)                       # 나머지 연산은 대부분의 키를 옮긴다
assert abs(table[100][0] - ideal) < 0.25 * ideal         # 가상 노드가 많으면 약 1/5 만 옮긴다
assert table[100][1] < table[1][1]                       # 가상 노드가 많을수록 부하가 고르다
print(f"PASS 노드 추가 때 나머지 연산은 {mod_moved}개, 일관된 해싱(가상 노드 100)은 {table[100][0]}개를 옮긴다")
