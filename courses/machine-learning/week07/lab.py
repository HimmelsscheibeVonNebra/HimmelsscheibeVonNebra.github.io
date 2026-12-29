# 7주차 · 나이브 베이즈: 단어 개수로 스팸을 가르는 다항 나이브 베이즈와 라플라스 평활
import math

TRAIN = [("무료 쿠폰 당첨", "스팸"), ("무료 당첨 클릭", "스팸"), ("쿠폰 클릭 무료 무료", "스팸"),
         ("회의 일정 공유", "정상"), ("과제 일정 확인", "정상"), ("회의 자료 공유", "정상"), ("무료 강의 자료", "정상")]
TEST = "무료 일정 클릭"
ALPHA = 1.0                          # 라플라스 평활 상수 (0 으로 바꾸면 무슨 일이 생기는지 본다)

classes = sorted({c for _, c in TRAIN})
vocab = sorted({w for doc, _ in TRAIN for w in doc.split()})
V = len(vocab)
prior, counts, totals = {}, {}, {}
for c in classes:
    docs = [doc for doc, label in TRAIN if label == c]
    prior[c] = len(docs) / len(TRAIN)                     # P(c) = 그 클래스 문서 수 / 전체 문서 수
    words = " ".join(docs).split()
    counts[c] = {w: words.count(w) for w in vocab}
    totals[c] = len(words)
    print(f"{c}: 문서 {len(docs)}개, P(c)={prior[c]:.4f}, 단어 {totals[c]}개")


def likelihood(word, c, alpha):      # P(w|c) = (count(w,c) + α) / (N_c + α·V)
    return (counts[c][word] + alpha) / (totals[c] + alpha * V)


def known(text):                      # 학습 때 한 번도 못 본 단어는 건너뛴다
    return [w for w in text.split() if w in vocab]


print(f"어휘 크기 V={V}")
print("단어    count(스팸) count(정상)  P(w|스팸)  P(w|정상)")
for w in known(TEST):
    print(f"{w}      {counts['스팸'][w]:5d} {counts['정상'][w]:9d} "
          f"{likelihood(w, '스팸', ALPHA):12.4f} {likelihood(w, '정상', ALPHA):10.4f}")


def log_joint(text, c, alpha):       # ln P(c) + Σ ln P(w|c): 곱 대신 로그의 합
    return math.log(prior[c]) + sum(math.log(likelihood(w, c, alpha)) for w in known(text))


joint = {c: log_joint(TEST, c, ALPHA) for c in classes}
z = sum(math.exp(v) for v in joint.values())              # 증거 P(문서) = Σ_c P(c)·P(문서|c)
post = {c: math.exp(v) / z for c, v in joint.items()}
for c in classes:
    print(f"ln P({c}, 문서) = {joint[c]:.4f}   P({c} | 문서) = {post[c]:.4f}")
answer = max(classes, key=lambda c: joint[c])
print(f"'{TEST}' -> {answer}")

# 평활이 없으면 한 번도 안 나온 단어 하나가 확률 전체를 0 으로 만든다
raw = {c: prior[c] * math.prod(likelihood(w, c, 0.0) for w in known(TEST)) for c in classes}
print(f"평활 없이(α=0): P(스팸, 문서)={raw['스팸']:.4f}, P(정상, 문서)={raw['정상']:.4f}")

assert V == 11 and totals == {"스팸": 10, "정상": 12}
assert abs(likelihood("무료", "스팸", 1.0) - 5 / 21) < 1e-12 and abs(likelihood("일정", "스팸", 1.0) - 1 / 21) < 1e-12
assert abs(sum(likelihood(w, "스팸", ALPHA) for w in vocab) - 1) < 1e-12   # 단어 분포의 합은 1
assert abs(sum(post.values()) - 1) < 1e-12 and answer == "스팸"
assert raw["스팸"] == 0.0 and raw["정상"] == 0.0
print(f"PASS '{TEST}' 는 {answer}, 사후확률 {post[answer]:.3f}, 평활이 없으면 두 클래스 모두 0")
