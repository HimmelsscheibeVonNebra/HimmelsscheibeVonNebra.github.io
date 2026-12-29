# 15주차 · 맵리듀스 단어 세기: 맵 → (컴바이너) → 파티션·셔플 → 리듀스, 그리고 실패한 태스크의 재실행
import zlib
from collections import Counter, defaultdict

DOCS = [                          # 입력 조각 하나가 맵 태스크 하나
    "the quick brown fox jumps over the lazy dog",
    "the dog barks and the fox runs",
    "a quick dog and a lazy fox",
    "the end of the fox and the dog",
]
R = 2                             # 리듀스 태스크 수
FAILED_MAP = 1                    # 첫 시도에서 결과를 잃는 맵 태스크 번호

def map_task(text):
    return [(word, 1) for word in text.split()]

def combine(pairs):                                      # 맵 쪽에서 미리 합친다 (리듀스와 같은 연산)
    local = Counter()
    for word, n in pairs:
        local[word] += n
    return sorted(local.items())

def partition(word):                                     # 같은 단어는 항상 같은 리듀스 태스크로 간다
    return zlib.crc32(word.encode()) % R

def reduce_task(word, values):
    return word, sum(values)

def run(use_combiner, fail=None):
    buckets = [defaultdict(list) for _ in range(R)]
    shuffled = attempts = 0
    for task, text in enumerate(DOCS):
        tries = 0
        while True:
            tries, attempts = tries + 1, attempts + 1
            pairs = map_task(text)
            if task == fail and tries == 1:
                continue                                 # 작업자가 죽어 중간 결과가 사라졌다 → 같은 조각을 다시 실행
            break
        if use_combiner:
            pairs = combine(pairs)
        shuffled += len(pairs)
        for word, n in pairs:
            buckets[partition(word)][word].append(n)     # 셔플: 키별로 값을 모은다
    output = [dict(reduce_task(w, vs) for w, vs in sorted(b.items())) for b in buckets]
    return output, shuffled, attempts

plain, plain_pairs, _ = run(False)
combined, combined_pairs, _ = run(True)
retried, _, attempts = run(True, fail=FAILED_MAP)

print("맵 태스크  입력 단어 수  컴바이너 뒤 쌍의 수")
for task, text in enumerate(DOCS):
    print(f"   {task}          {len(map_task(text)):>3}            {len(combine(map_task(text))):>3}")
print(f"셔플로 옮긴 쌍: 컴바이너 없음 {plain_pairs}개, 있음 {combined_pairs}개")
print("리듀스 0 의 입력 일부:", {w: [n for d in DOCS for x, n in map_task(d) if x == w] for w in list(plain[0])[:3]})
for r in range(R):
    print(f"리듀스 {r} 출력: {plain[r]}")
print(f"맵 태스크 {FAILED_MAP} 실패 뒤 재실행: 맵 실행 {attempts}회, 결과 동일 = {retried == plain}")

expected = Counter(" ".join(DOCS).split())
merged = {w: n for part in plain for w, n in part.items()}
assert merged == dict(expected) and combined == plain and retried == plain
assert not set(plain[0]) & set(plain[1])                 # 한 단어는 한 리듀스 태스크에만 나타난다
assert (plain_pairs, combined_pairs, attempts) == (31, 26, 5) and merged["the"] == 7
print(f"PASS 단어 {len(merged)}종의 합계가 직접 센 값과 같고, 컴바이너가 셔플 쌍을 {plain_pairs}개에서 {combined_pairs}개로 줄인다")
