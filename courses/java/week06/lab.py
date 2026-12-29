# 6주차 모형: equals/hashCode 계약과 HashSet 의 버킷
# HashSet 은 "해시가 같고, 그리고 equals 가 참"일 때만 같은 원소로 본다. 그 판정을 그대로 옮긴 모형이다.
from math import gcd

BUCKETS = 16
created = []                                      # 만든 객체 수 (객체별 고유 해시를 정하는 데 쓴다)

class Fraction:
    def __init__(self, num, den=1):               # Fraction(int whole) { this(whole, 1); }
        if den == 0:
            raise ValueError("분모는 0일 수 없습니다")
        g = gcd(abs(num), abs(den))
        self.num, self.den = num // g, den // g   # 약분해서 보관
        created.append(self)                      # Object.hashCode() 대신 쓰는 객체별 고유 값
        self.identity = (len(created) * 0x9E3779B1) & 0x7FFFFFFF

    def __repr__(self):
        return f"{self.num}/{self.den}"

def objects_hash(*values):                        # Objects.hash(a, b): 31 을 곱해 가며 더한다
    h = 1
    for v in values:
        h = (31 * h + v) & 0xFFFFFFFF
    return h

def make_set(use_equals, use_hash):
    table = [[] for _ in range(BUCKETS)]
    hash_of = (lambda f: objects_hash(f.num, f.den)) if use_hash else (lambda f: f.identity)
    same = (lambda a, b: (a.num, a.den) == (b.num, b.den)) if use_equals else (lambda a, b: a is b)

    def find(f):
        h = hash_of(f)
        bucket = table[(h ^ (h >> 16)) & (BUCKETS - 1)]
        return bucket, any(hash_of(g) == h and same(g, f) for g in bucket)

    def add(f):
        bucket, found = find(f)
        if not found:
            bucket.append(f)

    return table, add, lambda f: find(f)[1]

print("Objects.hash(1, 2) =", objects_hash(1, 2), "-> 버킷", objects_hash(1, 2) & (BUCKETS - 1))
print("equals  hashCode  크기  contains(1/2)  버킷")
results = {}
for use_equals in (False, True):
    for use_hash in (False, True):
        table, add, contains = make_set(use_equals, use_hash)
        add(Fraction(1, 2))
        add(Fraction(2, 4))                       # 약분하면 1/2
        size = sum(len(b) for b in table)
        found = contains(Fraction(1, 2))
        used = {i: b for i, b in enumerate(table) if b}
        results[use_equals, use_hash] = (size, found)
        print(f"{'O' if use_equals else 'X':^6}  {'O' if use_hash else 'X':^8}  {size:^4}  {str(found):^13}  {used}")

assert objects_hash(1, 2) == 994
assert results[True, True] == (1, True)           # 계약을 지킨 경우만 1개
assert results[False, False] == results[True, False] == results[False, True] == (2, False)
assert repr(Fraction(3)) == "3/1" and repr(Fraction(-2, 4)) == "-1/2"
try:
    Fraction(1, 0)
    raise AssertionError("거부해야 한다")
except ValueError as e:
    print("new Fraction(1, 0) ->", e)
print("PASS equals 와 hashCode 를 둘 다 구현한 경우에만 HashSet 크기가 1")
