# 2주차 실습: 카이사르·비즈네르 암호와 빈도 분석
from collections import Counter

PLAIN = ("security is not a product but a process the defender must protect every door "
         "while the attacker needs only one open window so we study how attacks work in order "
         "to build systems that fail safely we keep keys secret and algorithms public "
         "we log what happens and we review the logs because a control that nobody checks "
         "is only a decoration good design assumes that mistakes will happen "
         "and limits the damage when they do")
CAESAR_KEY = 7
VIGENERE_KEY = "LEMON"
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# 영어 글자 빈도(%), A~Z
ENGLISH = [8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.15, 0.8, 4.0, 2.4,
           6.7, 7.5, 1.9, 0.1, 6.0, 6.3, 9.1, 2.8, 1.0, 2.4, 0.15, 2.0, 0.07]


def vigenere(text, key, sign=1):
    """글자마다 키 글자만큼 민다. 키가 한 글자면 카이사르 암호다."""
    return "".join(A[(A.index(c) + sign * A.index(key[i % len(key)])) % 26] for i, c in enumerate(text))


def chi2(text):
    """영어 빈도와의 차이. 작을수록 영어에 가깝다."""
    count = Counter(text)
    return sum((count[c] - len(text) * p / 100) ** 2 / (len(text) * p / 100) for c, p in zip(A, ENGLISH))


def best_shift(text):
    return min(A, key=lambda k: chi2(vigenere(text, k, -1)))


def ic(text):
    """일치 지수: 무작위로 뽑은 두 글자가 같을 확률"""
    count = Counter(text)
    return sum(v * (v - 1) for v in count.values()) / (len(text) * (len(text) - 1))


letters = "".join(c for c in PLAIN.upper() if c in A)
print("평문 글자 수:", len(letters), " 가장 흔한 글자:", Counter(letters).most_common(3))

c1 = vigenere(letters, A[CAESAR_KEY])
print("카이사르 암호문 앞 30자:", c1[:30], " 가장 흔한 글자:", Counter(c1).most_common(3))
found = best_shift(c1)
print("빈도 분석으로 찾은 이동량:", A.index(found))
assert A.index(found) == CAESAR_KEY and vigenere(c1, found, -1) == letters

c2 = vigenere(letters, VIGENERE_KEY)
print("\n비즈네르 암호문 앞 30자:", c2[:30])
print("키 길이  열별 평균 일치 지수")
ics = {}
for n in range(1, 9):
    ics[n] = sum(ic(c2[i::n]) for i in range(n)) / n
    print(f"{n:>5}    {ics[n]:.4f}")
length = next(n for n in ics if ics[n] > 0.058)
key = "".join(best_shift(c2[i::length]) for i in range(length))
print("추정 키 길이:", length, " 복원한 키:", key)
assert length == len(VIGENERE_KEY) and key == VIGENERE_KEY
assert vigenere(c2, key, -1) == letters
assert ic(letters) > 0.06 and ics[1] < 0.05
print(f"PASS 카이사르 이동량 {CAESAR_KEY}과 비즈네르 키 {key}를 빈도만으로 복원")
