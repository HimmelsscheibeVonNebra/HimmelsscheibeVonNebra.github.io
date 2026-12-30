# 9주차 · 디코딩: 탐욕, 빔 탐색, 온도, top-k, top-p, 제약 디코딩
import math
import random

WORDS = ["비", "눈", "바람", "구름", "해", "달"]
Z = [3.0, 2.0, 1.5, 1.0, 0.0, -1.0]       # 다음 토큰의 로짓
TOP_K, TOP_P = 2, 0.8
BEAM, MAX_LEN, BANNED = 2, 9, "온다"
SEED, SAMPLES = 9, 4000
END = "끝"
MODEL = {                                 # 바이그램 언어 모형: 앞 토큰 → 다음 토큰의 확률
    "시작": {"날이": 0.5, "비가": 0.4, "참": 0.1},
    "날이": {"맑다": 0.35, "흐리다": 0.33, "춥다": 0.32},
    "비가": {"온다": 0.9, "그친다": 0.1},
    "참": {"맑다": 0.5, "춥다": 0.5},
    "또": {"온다": 0.6, "맑다": 0.4},
    **{w: {END: 0.9, "또": 0.1} for w in ("맑다", "흐리다", "춥다", "온다", "그친다")},
}


def softmax(z, temp=1.0):
    e = [math.exp((v - max(z)) / temp) for v in z]
    return [v / sum(e) for v in e]


def entropy(p):
    return sum(-v * math.log(v) for v in p if v > 0)


def truncate(p, k, limit):                # 확률이 큰 순서로 k 개까지, 누적 확률이 limit 이상이 될 때까지 남긴다
    chosen, mass = [], 0.0
    for i in sorted(range(len(p)), key=lambda i: -p[i])[:k]:
        if mass < limit:
            chosen.append(i)
            mass += p[i]
    return [p[i] / mass if i in chosen else 0.0 for i in range(len(p))], mass


def beam_search(model, width):            # 끝나지 않은 후보를 width 개만 남긴다
    beams, done = [(0.0, ["시작"])], []
    for _ in range(MAX_LEN):
        grown = [(s + math.log(q), seq + [w]) for s, seq in beams for w, q in model[seq[-1]].items()]
        grown = sorted(grown, reverse=True)[:width]
        done += [b for b in grown if b[1][-1] == END]
        beams = [b for b in grown if b[1][-1] != END]
    return max(done)


def all_sequences(model, seq=("시작",), prob=1.0):    # 길이 MAX_LEN 까지 전수 열거
    if seq[-1] == END:
        yield seq, prob
    elif len(seq) <= MAX_LEN:
        for w, q in model[seq[-1]].items():
            yield from all_sequences(model, seq + (w,), prob * q)


p = softmax(Z)
print("방법        " + "".join(f"{w:>7}" for w in WORDS) + "   엔트로피  남긴 확률")
rows = [(f"온도 {t}", softmax(Z, t), 1.0) for t in (0.5, 1.0, 2.0)]
rows += [(f"top-k {TOP_K}", *truncate(p, TOP_K, 1.0)), (f"top-p {TOP_P}", *truncate(p, len(p), TOP_P))]
for name, q, mass in rows:
    print(f"{name:<10}" + "".join(f"{v:8.3f}" for v in q) + f"{entropy(q):9.3f}{mass:9.3f}")
    if mass < 1:                          # 잘라 낸 분포: KL(q‖p) = −ln m, 총변동거리 = 1 − m
        assert abs(sum(a * math.log(a / b) for a, b in zip(q, p) if a > 0) + math.log(mass)) < 1e-12
        assert abs(sum(abs(a - b) for a, b in zip(q, p)) / 2 - (1 - mass)) < 1e-12

table = sorted(all_sequences(MODEL), key=lambda s: -s[1])
greedy, beam = beam_search(MODEL, 1), beam_search(MODEL, BEAM)
print(f"\n전수 열거 {len(table)}개, 확률 합 {sum(q for _, q in table):.4f}")
for name, (score, seq) in (("탐욕", greedy), (f"빔 {BEAM}", beam), ("전수", (math.log(table[0][1]), table[0][0]))):
    print(f"{name:<4} {' '.join(seq[1:]):<14} 확률 {math.exp(score):.4f}")
assert tuple(beam[1]) == table[0][0] and greedy[0] <= beam[0]

rng, hits = random.Random(SEED), 0
for _ in range(SAMPLES):
    w = "시작"
    seq = [w]
    while w != END:
        w = rng.choices(list(MODEL[w]), list(MODEL[w].values()))[0]
        seq.append(w)
    hits += tuple(seq) == table[0][0]
print(f"표본 {SAMPLES}개 가운데 최빈 문장의 비율 {hits / SAMPLES:.4f} (이론 {table[0][1]:.4f})")
assert abs(hits / SAMPLES - table[0][1]) < 0.03       # 표준 오차의 약 4배

masked = {c: {w: q / sum(v for u, v in d.items() if u != BANNED) for w, q in d.items() if w != BANNED}
          for c, d in MODEL.items()}      # 금지 토큰을 막고 단계마다 정규화
allowed = [(s, q) for s, q in table if BANNED not in s]
true_rain = sum(q for s, q in allowed if s[1] == "비가") / sum(q for _, q in allowed)
print(f"'{BANNED}' 금지: 첫 토큰이 '비가'일 확률  마스크 {masked['시작']['비가']:.4f}, 조건부 분포 {true_rain:.4f}")
assert all(BANNED not in s for s, _ in all_sequences(masked)) and abs(true_rain - masked["시작"]["비가"]) > 0.001
print("PASS 빔 탐색은 최빈 문장을 찾았고, 단계별 마스크는 조건부 분포와 다르다")
