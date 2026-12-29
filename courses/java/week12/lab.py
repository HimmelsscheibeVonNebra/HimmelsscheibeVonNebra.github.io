# 12주차 모형: HashMap 의 해시, 버킷, 크기 조정과 단어 빈도, 스택으로 괄호 검사
# String.hashCode 와 버킷 번호 계산은 Java 와 같은 식이다. 긴 버킷을 트리로 바꾸는 단계는 뺐다.
TEXT = "to be or not to be"
LOAD_FACTOR = 0.75
KEY_COUNT = 13          # 크기 조정을 볼 때 넣을 키의 수

def string_hash(s):                    # s[0]*31^(n-1) + ... + s[n-1], int 범위로 감긴다
    h = 0
    for ch in s:
        h = (31 * h + ord(ch)) & 0xFFFFFFFF
    return h

def index_of(key, n):                  # 위쪽 16비트를 섞은 뒤 아래 비트로 버킷을 고른다
    h = string_hash(key)
    return (h ^ (h >> 16)) & (n - 1)

class HashMap:
    def __init__(self):
        self.table, self.size, self.resizes = [[] for _ in range(16)], 0, []

    def get(self, key, default=None):
        for k, v in self.table[index_of(key, len(self.table))]:
            if k == key:
                return v
        return default

    def put(self, key, value):
        bucket = self.table[index_of(key, len(self.table))]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)           # 같은 키면 값만 바꾼다
                return
        bucket.append((key, value))
        self.size += 1
        if self.size > len(self.table) * LOAD_FACTOR:      # 임계값을 넘으면 표를 두 배로
            old, self.table = self.table, [[] for _ in range(len(self.table) * 2)]
            self.resizes.append((self.size, len(self.table)))
            for k, v in (e for b in old for e in b):
                self.table[index_of(k, len(self.table))].append((k, v))

freq = HashMap()
print("단어  hashCode  버킷(16칸)")
for word in TEXT.split():
    freq.put(word, freq.get(word, 0) + 1)          # freq.put(word, freq.getOrDefault(word, 0) + 1)
    print(f"{word:<4}  {string_hash(word):>8}  {index_of(word, 16):>4}")
hash_order = [e for b in freq.table for e in b]
print("HashMap 순회 순서:", hash_order, "/ TreeMap 순서:", sorted(hash_order))
assert sorted(hash_order) == [("be", 2), ("not", 1), ("or", 1), ("to", 2)] and string_hash("not") == 109267
assert index_of("be", 16) == index_of("or", 16) == 3          # 충돌: 한 버킷에 두 키

big = HashMap()
for i in range(KEY_COUNT):
    key = f"k{i}"
    before = index_of(key, 16)
    big.put(key, i)
    assert index_of(key, 32) in (before, before + 16)         # 32칸이 되면 그대로이거나 16칸 뒤로
print(f"키 {KEY_COUNT}개를 넣는 동안의 크기 조정 (원소 수, 새 표 크기):", big.resizes)
assert big.resizes[:1] == [(13, 32)] and all(big.get(f"k{i}") == i for i in range(KEY_COUNT))
def balanced(text):                    # Deque<Character> stack 의 push / pop
    stack, pair = [], {")": "(", "]": "[", "}": "{"}
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif not stack or stack.pop() != pair[ch]:
            return False
    return not stack

print("괄호 검사:", {t: balanced(t) for t in ("{[()]}", "([)]", "(()")})
assert balanced("{[()]}") and not balanced("([)]") and not balanced("(()")
print("PASS 빈도 {be=2, not=1, or=1, to=2}, be 와 or 는 버킷 3에서 충돌, 13번째 원소에서 32칸으로")
