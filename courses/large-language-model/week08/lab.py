# 8주차 · 데이터와 스케일링 법칙: 민해시 중복 제거, 로그 축의 거듭제곱 법칙, 연산 예산 나누기
import itertools
import math
import random

DOCS = ["the cat sat on the mat and looked at the small bird",
        "the cat sat on the mat and looked at the tiny bird",
        "a model learns from text and the text must be clean",
        "the cat sat on the mat and looked at the small bird again",
        "we count tokens before we train and after we filter"]
TEST = "a model learns from text and the text must be long"      # 평가 문항: 학습 자료와 겹치는지 본다
K, SHINGLE, THRESHOLD, SEED = 128, 3, 0.5, 8                      # 해시 수, 조각 길이(글자), 중복 기준, 시드
A_N, ALPHA, B_D, BETA, C0 = 6.0, 0.30, 9.0, 0.40, 1.5             # 지어낸 법칙 L = C0 + A·N^−α + B·D^−β
PRIME = 2 ** 31 - 1
rng = random.Random(SEED)


def shingles(text):                                  # 길이 SHINGLE 인 글자 조각의 집합
    return {text[i:i + SHINGLE] for i in range(len(text) - SHINGLE + 1)}


def jaccard(a, b):
    return len(a & b) / len(a | b)


HASHES = [(rng.randrange(1, PRIME), rng.randrange(PRIME)) for _ in range(K)]


def signature(items):                                # 해시마다 집합의 최솟값 하나만 남긴다
    codes = [int.from_bytes(s.encode(), "big") % PRIME for s in items]
    return [min((a * x + b) % PRIME for x in codes) for a, b in HASHES]


small_a, small_b = {0, 1, 2, 3}, {2, 3, 4}           # 순열 120개를 모두 세어 P(최솟값이 같음) = J 를 확인
perms = list(itertools.permutations(range(5)))
same = sum(min(p[x] for x in small_a) == min(p[x] for x in small_b) for p in perms)
print(f"순열 {len(perms)}개 가운데 최솟값이 같은 것 {same}개, 자카드 {jaccard(small_a, small_b):.2f}")

sets = [shingles(d) for d in DOCS]
sigs = [signature(s) for s in sets]
print("문서 쌍   자카드  민해시 추정")
errors = []
for i, j in itertools.combinations(range(len(DOCS)), 2):
    exact, guess = jaccard(sets[i], sets[j]), sum(a == b for a, b in zip(sigs[i], sigs[j])) / K
    errors.append(abs(exact - guess))
    print(f"  {i}-{j}     {exact:.3f}   {guess:.3f}")
kept = []
for i, s in enumerate(sigs):                         # 이미 남긴 문서와 비슷하면 버린다
    if all(sum(a == b for a, b in zip(s, sigs[j])) / K < THRESHOLD for j in kept):
        kept.append(i)
leak = max((jaccard(shingles(TEST), sets[i]), i) for i in kept)
print(f"남긴 문서 {kept}, 평가 문항과 가장 비슷한 문서 {leak[1]} (자카드 {leak[0]:.3f})")


def fit(xs, ys):                                     # 최소제곱 직선: 기울기와 절편
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return slope, my - slope * mx


sizes = [10 ** (k / 2) for k in range(4, 13)]        # N = 10² … 10⁶, D 는 충분히 커서 그 항을 무시한다
loss = [C0 + A_N * n ** -ALPHA * math.exp(rng.gauss(0, 0.02)) for n in sizes]
logs = [math.log(n) for n in sizes]
slope, cut = fit(logs, [math.log(v - C0) for v in loss])
naive = [fit(logs[a:b], [math.log(v) for v in loss[a:b]])[0] for a, b in ((0, 5), (4, 9))]
print("크기 N 와 손실:", "  ".join(f"{n:.0f}:{v:.3f}" for n, v in list(zip(sizes, loss))[::2]))
print(f"하한을 뺀 맞춤: α = {-slope:.3f} (참값 {ALPHA}), A = {math.exp(cut):.2f} (참값 {A_N})")
print(f"하한을 빼지 않은 기울기: 작은 쪽 절반 {naive[0]:.3f}, 큰 쪽 절반 {naive[1]:.3f}")


def split(budget):                                   # N·D = budget 에서 L 을 최소로 하는 N 의 닫힌 식
    return (ALPHA * A_N / (BETA * B_D) * budget ** BETA) ** (1 / (ALPHA + BETA))


def law(n, d):
    return C0 + A_N * n ** -ALPHA + B_D * d ** -BETA


print("예산        N*        D*      손실    격자에서 찾은 N")
for budget in (1e8, 1e10, 1e12):
    n = split(budget)
    grid = min((10 ** (k / 100) for k in range(100, 1100)), key=lambda x: law(x, budget / x))
    print(f"{budget:.0e} {n:9.3g} {budget / n:9.3g}   {law(n, budget / n):.4f}   {grid:.3g}")
    assert abs(math.log10(grid / n)) <= 0.0051 and law(n, budget / n) <= law(grid, budget / grid)

assert same / len(perms) == jaccard(small_a, small_b)
assert max(errors) < 4 * 0.5 / math.sqrt(K) and kept == [0, 2, 4] and leak[1] == 2
assert abs(-slope - ALPHA) < 0.02 and naive[0] < naive[1] < 0
print(f"PASS 중복 제거로 {len(DOCS)}개 가운데 {len(kept)}개를 남기고, 지수 {-slope:.3f} 와 최적 분할이 닫힌 식과 맞는다")
