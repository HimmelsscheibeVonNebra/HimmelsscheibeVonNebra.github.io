# 5주차: 표 채우기(table-filling) 알고리즘으로 DFA 를 최소화하고 구별 문자열을 찾는다.
from itertools import combinations, product

SIGMA = "01"
MOD = 6                                  # 상태 r = 읽은 이진수를 6 으로 나눈 나머지
STATES = list(range(MOD))
DELTA = {(r, b): (2 * r + int(b)) % MOD for r in STATES for b in SIGMA}
START, FINAL = 0, {0, 3}                 # 3 의 배수를 수락한다 (상태가 남는 DFA)


def table_filling():
    """구별되는 상태 쌍과 그 증거(구별 문자열)를 라운드별로 찾는다."""
    witness = {frozenset(pq): "" for pq in combinations(STATES, 2)
               if (pq[0] in FINAL) != (pq[1] in FINAL)}          # 0라운드: ε 으로 구별
    rounds = [len(witness)]
    while True:
        new = {}
        for p, q in combinations(STATES, 2):
            if frozenset((p, q)) in witness:
                continue
            for c in SIGMA:
                nxt = frozenset((DELTA[(p, c)], DELTA[(q, c)]))
                if nxt in witness:                               # 한 기호 뒤에 구별되면 지금도 구별된다
                    new[frozenset((p, q))] = c + witness[nxt]
                    break
        if not new:
            return witness, rounds
        witness.update(new)
        rounds.append(len(new))


def run(delta, q, w):
    for c in w:
        q = delta[(q, c)]
    return q


witness, rounds = table_filling()
print("라운드별로 새로 표시된 쌍:", rounds, "/ 전체 쌍", len(list(combinations(STATES, 2))))
for p, q in combinations(STATES, 2):
    w = witness.get(frozenset((p, q)))
    print(f"  ({p},{q})", "동치" if w is None else f"구별: '{w or 'ε'}'")
    if w is not None:                    # 증거 문자열을 실제로 돌려 보면 한쪽만 수락한다
        assert (run(DELTA, p, w) in FINAL) != (run(DELTA, q, w) in FINAL)

# 표시되지 않은 쌍끼리 묶어 동치류를 만들고 몫 DFA 를 구성한다.
block = {s: min(t for t in STATES if t == s or frozenset((s, t)) not in witness) for s in STATES}
classes = sorted({b: [s for s in STATES if block[s] == b] for b in block.values()}.values())
min_delta = {(block[s], c): block[DELTA[(s, c)]] for s in STATES for c in SIGMA}
min_final = {block[s] for s in FINAL}
print("동치류:", classes)
for b in sorted(set(block.values())):
    print(f"  [{b}] 0 → [{min_delta[(b, '0')]}]  1 → [{min_delta[(b, '1')]}]", "수락" if b in min_final else "")

words = ["".join(p) for k in range(9) for p in product(SIGMA, repeat=k)]
assert all((run(DELTA, START, w) in FINAL) == (run(min_delta, block[START], w) in min_final) for w in words)
if (MOD, FINAL) == (6, {0, 3}):       # 기본 입력일 때의 기대값
    assert classes == [[0, 3], [1, 4], [2, 5]] and rounds == [8, 4]
# Myhill–Nerode: 동치류마다 대표 문자열을 잡으면 서로 다른 대표는 어떤 접미사로 구별된다.
reps = {b: min((w for w in words if run(min_delta, block[START], w) == b), key=len) for b in set(block.values())}
print("동치류의 대표 문자열:", {b: reps[b] or "ε" for b in sorted(reps)})
for a, b in combinations(sorted(reps), 2):
    z = witness[frozenset((a, b))]
    print(f"  '{reps[a] or 'ε'}' 와 '{reps[b]}' 는 접미사 '{z or 'ε'}' 로 구별")
print(f"PASS 상태 {MOD}개 DFA 를 {len(classes)}개로 최소화, 문자열 {len(words)}개에서 같은 언어")
