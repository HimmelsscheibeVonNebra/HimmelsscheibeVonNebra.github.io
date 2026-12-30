# 9주차 종합 실습 · 귀납 단계, 삽입 정렬의 불변식, 종료 조건
from collections import Counter
from itertools import permutations, product

LAST = 8                                   # 1단계: 검사할 n 의 개수
DATA = [3, 1, 2, 1]                        # 2단계: 정렬할 배열
BASE, EXPONENT = 3, 13                     # 2단계: 거듭제곱
CASES = ([3, 2, 1], [2, 1, 3])             # 3단계

# %% 1단계 · 기저와 귀납 단계
print("[1단계] n, 합, 다음 항을 더한 값, 공식 (n+1)(n+2)/2")
for n in range(LAST):
    total = sum(range(1, n + 1))
    assert total + n + 1 == (n + 1) * (n + 2) // 2
    print(n, total, total + n + 1, (n + 1) * (n + 2) // 2)
step_ok = all((n * n + n) % 2 == 0 or ((n + 1)**2 + n + 1) % 2 == 1 for n in range(100))
true_at = [n for n in range(100) if (n * n + n) % 2 == 1]
print(f"거짓 주장 'n²+n 은 홀수다': 귀납 단계 {step_ok}, 0~99 에서 성립하는 n {len(true_at)}개, 첫 반례 n=0")
assert step_ok and not true_at


# %% 2단계 · 정렬 접두부 추적
def insertion_sort(values, trace=False):
    data = list(values)
    original = data.copy()
    for end in range(1, len(data)):
        value = data[end]
        i = end
        while i and data[i - 1] > value:
            data[i] = data[i - 1]
            i -= 1
        data[i] = value
        prefix = data[:end + 1]
        assert prefix == sorted(prefix), "정렬성이 깨졌다"
        assert Counter(prefix) == Counter(original[:end + 1]), "원소 보존이 깨졌다"
        if trace:
            print(end, prefix, f" 넣은 값 {value}, 옮긴 칸 {end - i}, 남은 부분 {data[end + 1:]}")
    return data


def power(b, e, trace=False):              # 불변식 r·b^e = B^E, 종료를 보이는 값은 e
    r, goal = 1, b**e
    while e:
        if trace:
            print(f"  r={r}, b={b}, e={e}: r·b^e = {r * b**e}")
        assert r * b**e == goal
        if e % 2:
            r *= b
        b, e = b * b, e // 2
    return r


print("[2단계] 입력", DATA)
insertion_sort(DATA, trace=True)
tested = [xs for k in range(5) for xs in product(range(3), repeat=k)]
assert all(insertion_sort(xs) == sorted(xs) for xs in tested)
print(f"  길이 0~4, 값 0~2 인 입력 {len(tested)}개에서 불변식이 모두 유지된다")
print(f"  {BASE}^{EXPONENT} = {power(BASE, EXPONENT, trace=True)}")
assert all(power(b, e) == b**e for b in range(5) for e in range(12))


# %% 3단계 · 종료 조건이 틀린 구현
def stops_early(values):                   # 마지막 원소를 처리하지 않는다
    return sorted(values[:-1]) + list(values[-1:])


print("[3단계] 마지막 원소를 빼먹은 정렬")
for values in CASES:
    partial = stops_early(values)
    print(values, "접두부", partial[:-1], "전체 성공", partial == sorted(values))
factorial = 1
for n in range(1, 6):
    good = [p for p in permutations(range(1, n + 1)) if stops_early(p) == sorted(p)]
    print(f"  길이 {n}: 순열 {factorial * n}개 중 우연히 성공 {len(good)}개")
    assert len(good) == factorial and all(p[-1] == n for p in good)
    factorial *= n
counter = next(p for n in range(1, 6) for p in permutations(range(1, n + 1)) if stops_early(p) != sorted(p))
print(f"거짓 주장 '이 구현은 항상 정렬한다': 가장 짧은 반례 {list(counter)}")
print("PASS 불변식은 모든 작은 입력에서 유지되고, 기저나 종료가 틀린 주장은 반례가 나온다")
