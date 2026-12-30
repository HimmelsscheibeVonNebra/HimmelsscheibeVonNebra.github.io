# 2주차 · 바이트 수준 BPE: UTF-8 바이트에서 시작해 병합을 배우고, 그 순서대로 인코딩한다
import re
import unicodedata
from collections import Counter

CORPUS = ("학교 학생 대학 대학교 대학생 학교 학생 대학교 학교에 학생이 "
          "학교에서 대학교에서 학생이 학교에 대학에서 학생은 학교는 대학생은")
MERGES = 20
TEXTS = ["대학교에서 학생이", "학교에 갔다", "school", "학교★"]
TOY = {"bc": 5, "ab": 3, "cd": 2}           # 탐욕 병합이 최소 토큰 수를 놓치는 말뭉치 (단어: 빈도)
def split(text):                            # 앞 공백을 단어에 붙여 자른다. 병합은 조각을 넘지 않는다
    return re.findall(r" ?[^ ]+| +", text)

def to_bytes(piece):
    return [bytes([b]) for b in piece.encode("utf-8")]

def merge(seq, pair):                       # 왼쪽부터 겹치지 않게 pair 를 하나로 합친다
    out, i = [], 0
    while i < len(seq):
        hit = tuple(seq[i:i + 2]) == pair
        out.append(b"".join(pair) if hit else seq[i])
        i += 2 if hit else 1
    return out

def train(freq, n):                         # 돌려주는 값: [(쌍, 빈도, 병합 뒤 말뭉치의 토큰 수)]
    words, log = [(to_bytes(w), c) for w, c in freq.items()], []
    for _ in range(n):
        pairs = Counter()
        for seq, c in words:
            for p in zip(seq, seq[1:]):
                pairs[p] += c
        if not pairs:
            break
        best = max(pairs, key=lambda p: (pairs[p], p))      # 동률이면 바이트 값이 큰 쪽 (미리 정한 규칙)
        words = [(merge(seq, best), c) for seq, c in words]
        log.append((best, pairs[best], sum(len(seq) * c for seq, c in words)))
    return log

def encode(text, rules):                    # 조각마다, 지금 있는 쌍 가운데 가장 먼저 배운 것부터 합친다
    out = []
    for seq in map(to_bytes, split(text)):
        while known := [p for p in zip(seq, seq[1:]) if p in rules]:
            seq = merge(seq, min(known, key=rules.index))
        out += seq
    return out

def shortest(data, vocab):                  # 동적 계획법: 어휘만으로 나눌 때의 최소 토큰 수
    best = [0]
    for j in range(1, len(data) + 1):
        best.append(min(best[i] + 1 for i in range(j) if data[i:j] in vocab or j - i == 1))
    return best[-1]

def show(tok):                              # 온전한 글자가 아니면 16진수로 보여 준다
    text = tok.decode("utf-8", errors="replace")
    return "<" + tok.hex(" ").upper() + ">" if "\ufffd" in text else text.replace(" ", "_")

for ch in "학교aé":
    print(f"{ch}  U+{ord(ch):04X}  UTF-8 {ch.encode().hex(' ').upper()}, 분해형(NFD) {len(unicodedata.normalize('NFD', ch).encode())}바이트")
log, size = train(Counter(split(CORPUS)), MERGES), len(CORPUS.encode())
rules = [pair for pair, _, _ in log]
print(f"말뭉치 {len(CORPUS)}글자, {size}바이트. 병합 {len(log)}번 → 어휘 256 + {len(log)}개")
for i, ((a, b), c, n) in enumerate(log, 1):
    print(f"  {i:2d}. {show(a)} + {show(b)} → {show(a + b)}  (빈도 {c}, 토큰 {n})")
for t in TEXTS:
    toks = encode(t, rules)
    print(f"{t!r}: 글자 {len(t)}, 바이트 {len(t.encode())}, 토큰 {len(toks)}  [{' | '.join(map(show, toks))}]")
toy = [pair for pair, _, _ in train(TOY, 3)]
toy_toks, toy_min = encode("abcd", toy), shortest(b"abcd", {a + b for a, b in toy})
print(f"엇갈리는 예: 병합 {[show(a + b) for a, b in toy]}, abcd → {[show(t) for t in toy_toks]}, 최소 {toy_min}토큰")

for cp in range(0xAC00, 0xD7A4, 97):        # 1110xxxx 10xxxxxx 10xxxxxx 에 16비트를 나누어 담는다
    assert bytes([0xE0 | cp >> 12, 0x80 | cp >> 6 & 63, 0x80 | cp & 63]) == chr(cp).encode()
sizes = [size] + [n for _, _, n in log]
assert all(x - y == c for x, y, (_, c, _) in zip(sizes, sizes[1:], log))    # 병합 한 번에 빈도만큼 준다
for t in TEXTS + [CORPUS, "처음 보는  글 ñ"]:
    in_order = [to_bytes(p) for p in split(t)]
    for pair in rules:                      # 검산: 규칙을 배운 순서대로 한 번씩 적용해도 같다
        in_order = [merge(s, pair) for s in in_order]
    assert len(toy_toks) > toy_min and encode(t, rules) == sum(in_order, []) and b"".join(encode(t, rules)).decode() == t
print(f"PASS BPE {len(log)}회 병합, 말뭉치 {size}바이트 → {sizes[-1]}토큰, 모든 글이 손실 없이 복원된다")
