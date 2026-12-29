# 11주차 · 배열로 만든 최소 힙: 넣기, 꺼내기, 한 번에 만들기, 힙 정렬, 상위 k개
KEYS = [5, 3, 8, 1]                     # 차례로 넣을 값
N = 1023                                # 힙 만들기 비교 실험의 원소 수
STREAM, K = [7, 2, 9, 4, 11, 5, 8], 3   # 상위 K개를 고를 입력

def sift_up(a, i, stat):            # 부모 (i-1)//2 보다 작은 동안 위로 올린다
    while i > 0:
        p = (i - 1) // 2
        stat[0] += 1
        if a[p] <= a[i]:
            break
        a[p], a[i] = a[i], a[p]
        i = p

def sift_down(a, i, stat):          # 자식 2i+1, 2i+2 중 더 작은 쪽과 바꾸며 내린다
    while 2 * i + 1 < len(a):
        c = 2 * i + 1
        if c + 1 < len(a):          # 자식이 둘일 때만 서로 비교한다
            stat[0] += 1
            if a[c + 1] < a[c]:
                c += 1
        stat[0] += 1
        if a[i] <= a[c]:
            break
        a[i], a[c] = a[c], a[i]
        i = c

def push(a, x, stat):               # 끝에 넣고 위로 올린다
    a.append(x)
    sift_up(a, len(a) - 1, stat)
def pop(a, stat):                   # 루트를 꺼내고 마지막 원소를 올린 뒤 내린다
    a[0], a[-1] = a[-1], a[0]
    top = a.pop()
    sift_down(a, 0, stat)
    return top

def build(a, stat):                 # 마지막 부모부터 거꾸로 내리기
    for i in range(len(a) // 2 - 1, -1, -1):
        sift_down(a, i, stat)
def is_heap(a):
    return all(a[(i - 1) // 2] <= a[i] for i in range(1, len(a)))

heap, stat = [], [0]
for x in KEYS:
    push(heap, x, stat)
    print(f"  {x} 삽입 -> {heap}")
after_push = heap[:]
top = pop(heap, stat)
print(f"꺼낸 값 {top}, 남은 배열 {heap}")
jobs = []
for job in [(3, 0), (1, 1), (2, 2), (1, 3)]:        # (우선순위, 번호): 같으면 번호가 작은 것이 먼저
    push(jobs, job, stat)
order = [pop(jobs, stat) for _ in range(4)]
print(f"작업이 나오는 순서 {order}")
assert (after_push, top, heap) == ([1, 3, 8, 5], 1, [3, 5, 8]) and order == [(1, 1), (1, 3), (2, 2), (3, 0)]
data = list(range(N, 0, -1))                        # 내림차순 입력: 하나씩 넣기에 가장 불리하다
one_by_one, at_once, a, b = [0], [0], [], data[:]
for x in data:
    push(a, x, one_by_one)
build(b, at_once)
print(f"원소 {N}개 힙 만들기 비교 횟수: 하나씩 넣기 {one_by_one[0]}, 한 번에 만들기 {at_once[0]}")
assert is_heap(a) and is_heap(b) and at_once[0] < 2 * N < one_by_one[0]
out, best = [pop(b, stat) for _ in range(N)], []    # 힙 정렬: 최솟값을 n 번 꺼낸다
for x in STREAM:                                    # 크기 K 인 최소 힙에 큰 값 K 개만 남긴다
    push(best, x, stat)
    if len(best) > K:
        pop(best, stat)
print(f"힙 정렬 앞 5개 {out[:5]}, {STREAM} 의 상위 {K}개 {sorted(best)}, 그때 힙의 루트 {best[0]}")
assert out == sorted(data) and sorted(best) == sorted(STREAM)[-K:]
print(f"PASS 힙 {after_push} -> pop 후 {heap}, 만들기 비교 {one_by_one[0]} 대 {at_once[0]}")
