# 15주차 · 삽입·합병·퀵·계수 정렬의 비교 횟수와 안정성
N, KEY_RANGE = 64, 16               # 레코드 수, 키의 종류 (키는 0 ~ 15, 같은 키가 여러 번 나온다)

def less(a, b, stat):               # 키만 비교하고 횟수를 센다. 레코드는 (키, 번호)
    stat[0] += 1
    return a[0] < b[0]
def insertion(a, stat):
    for i in range(1, len(a)):
        x, j = a[i], i
        while j > 0 and less(x, a[j - 1], stat):    # 엄격히 작을 때만 민다 -> 안정
            a[j] = a[j - 1]
            j -= 1
        a[j] = x

def merge_sort(a, stat):
    if len(a) < 2:
        return a
    left, right = merge_sort(a[:len(a) // 2], stat), merge_sort(a[len(a) // 2:], stat)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if less(right[j], left[i], stat):           # 같으면 왼쪽 것을 먼저 -> 안정
            out.append(right[j]); j += 1
        else:
            out.append(left[i]); i += 1
    return out + left[i:] + right[j:]

def partition(a, lo, hi, stat):     # 마지막 원소가 기준값. 끝나면 기준값은 제자리에 놓인다
    i = lo
    for j in range(lo, hi):
        if less(a[j], a[hi], stat):
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]
    return i
def quick(a, stat, lo, hi):
    if lo < hi:
        p = partition(a, lo, hi, stat)
        quick(a, stat, lo, p - 1)
        quick(a, stat, p + 1, hi)

def counting(a, stat):              # 비교하지 않고 키가 몇 번 나왔는지 센다
    start, out = [0] * (KEY_RANGE + 1), [None] * len(a)
    for key, _ in a:
        start[key + 1] += 1
    for k in range(KEY_RANGE):
        start[k + 1] += start[k]    # 누적합 = 그 키가 들어갈 첫 자리
    for rec in a:
        out[start[rec[0]]] = rec
        start[rec[0]] += 1
    a[:] = out

keys = [(i * 7 + 3) % KEY_RANGE for i in range(N)]      # 0 ~ 15 가 섞여서 네 번씩 나온다
inputs, table = {"섞임": keys, "정렬됨": sorted(keys), "역순": sorted(keys, reverse=True)}, {}
print("비교 횟수    섞임   정렬됨     역순   안정")
for name, sort in {"삽입": insertion, "합병": merge_sort, "퀵": lambda a, s: quick(a, s, 0, len(a) - 1), "계수": counting}.items():
    counts, stable = [], True
    for data in inputs.values():
        a, stat = [(k, i) for i, k in enumerate(data)], [0]
        a = sort(a, stat) or a                      # 합병 정렬만 새 배열을 돌려준다
        assert [r[0] for r in a] == sorted(data) and len(set(a)) == N
        stable = stable and a == sorted(a)          # 같은 키끼리 번호 순서가 유지되었는가
        counts.append(stat[0])
    table[name] = counts + [stable]
    print(f"{name:<6}" + "".join(f"{c:>8}" for c in counts) + f"   {'예' if stable else '아니오'}")
a = [(k, i) for i, k in enumerate([5, 2, 4, 7, 1, 3])]
p = partition(a, 0, len(a) - 1, [0])
print(f"[5, 2, 4, 7, 1, 3] 분할 한 번 -> {[r[0] for r in a]}, 기준값 3 의 자리 {p}")
assert ([r[0] for r in a], p) == ([2, 1, 3, 7, 5, 4], 2) and table["삽입"][1] == N - 1 and table["계수"][:3] == [0, 0, 0]
assert table["퀵"][1] > table["합병"][1] and [table[n][3] for n in table] == [True, True, False, True]
print(f"PASS n={N}: 삽입은 정렬된 입력에서 {N - 1}번, 퀵은 정렬된 입력에서 {table['퀵'][1]}번, 계수 정렬 0번")
