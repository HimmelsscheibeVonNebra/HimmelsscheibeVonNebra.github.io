# 14주차 실습: BPE 병합 추적, 새 단어의 토큰화, temperature 에 따른 다음 토큰 확률과 추첨
import math
from collections import Counter

CORPUS = {"low": 5, "lower": 2, "newest": 6, "widest": 3}    # 단어: 빈도
MERGES = 4
NEW_WORD = "lowest"
LOGITS = {"고양이": 2.0, "강아지": 1.0, "자동차": 0.0}        # 다음 토큰 후보의 점수
TEMPERATURES = [0.5, 1.0, 2.0]
U = 0.85                                                     # 추첨에 쓸 난수(0~1)를 고정한다

def count_pairs(words):
    pairs = Counter()
    for symbols, freq in words.items():
        for pair in zip(symbols, symbols[1:]):
            pairs[pair] += freq                  # 단어 빈도만큼 센다
    return pairs

def merge(symbols, pair):
    out, i = [], 0
    while i < len(symbols):
        if tuple(symbols[i:i + 2]) == pair:
            out.append(symbols[i] + symbols[i + 1])
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return tuple(out)

def softmax_t(logits, t):
    exps = [math.exp(v / t) for v in logits.values()]
    return [e / sum(exps) for e in exps]

def sample(probs, u):
    """누적확률이 u를 처음 넘는 후보를 고른다."""
    total = 0.0
    for index, p in enumerate(probs):
        total += p
        if u < total:
            return index
    return len(probs) - 1

print("[1] BPE: 가장 자주 나오는 이웃 쌍을 하나씩 병합")
words = {tuple(word): freq for word, freq in CORPUS.items()}
rules = []
for step in range(1, MERGES + 1):
    pairs = count_pairs(words)
    best = max(pairs, key=lambda p: (pairs[p], p))            # 동률이면 사전순으로 뒤쪽
    rules.append(best)
    words = {merge(symbols, best): freq for symbols, freq in words.items()}
    print(f"  병합 {step}: {best[0]}+{best[1]} (빈도 {pairs[best]}) → {[' '.join(s) for s in words]}")

pieces = tuple(NEW_WORD)
for rule in rules:
    pieces = merge(pieces, rule)
utf8 = len(NEW_WORD.encode("utf-8"))
print(f"[2] 처음 보는 단어 {NEW_WORD!r} → {list(pieces)} (글자 {len(NEW_WORD)}, UTF-8 {utf8}바이트, 토큰 {len(pieces)}개)")

print(f"[3] temperature 별 확률과 추첨 (u = {U})")
names, picks = list(LOGITS), {}
for t in TEMPERATURES:
    probs = softmax_t(LOGITS, t)
    picks[t] = names[sample(probs, U)]
    print(f"  T={t:<3} " + "  ".join(f"{n} {p:.3f}" for n, p in zip(names, probs)) + f"  → 추첨 {picks[t]}")
greedy = max(LOGITS, key=LOGITS.get)
print(f"  탐욕 선택은 temperature 와 무관하게 {greedy}")

p1, p2 = softmax_t(LOGITS, 1.0), softmax_t(LOGITS, 2.0)
first = count_pairs({tuple(w): f for w, f in CORPUS.items()})
if CORPUS == {"low": 5, "lower": 2, "newest": 6, "widest": 3}:
    assert rules[0] == ("s", "t") and first[("s", "t")] == first[("e", "s")] == 9      # 첫 단계는 동률
values, g = list(LOGITS.values()), names.index(greedy)
assert "".join(pieces) == NEW_WORD and abs(p1[0] / p1[1] - math.exp(values[0] - values[1])) < 1e-9
assert p2[g] <= p1[g] <= softmax_t(LOGITS, 0.5)[g] and abs(sum(p2) - 1) < 1e-12
assert all(max(zip(softmax_t(LOGITS, t), names))[1] == greedy for t in TEMPERATURES)
print("PASS BPE 병합 4회, 새 단어의 조각 분해, temperature 가 확률의 간격만 바꾸는 것을 확인")
