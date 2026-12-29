# 4주차 모형: 호출 스택과 힙으로 보는 값 전달, 선택 정렬, 재귀 깊이
# 스택 프레임은 dict, 힙은 주소 -> 배열 dict 로 단순화했다. 실제 JVM 의 주소는 볼 수 없다.
DATA = [50, 20, 40, 10, 30]
heap = {}
stack = []

def new_array(values):
    ref = f"@{100 + len(heap)}"
    heap[ref] = list(values)
    return ref

def show(when):
    frames = " | ".join(f"{name}{vars_}" for name, vars_ in stack)
    print(f"{when:<14} 스택: {frames}   힙: {heap}")

def swap(a, b):                       # static void swap(int a, int b)
    stack.append(("swap", {"a": a, "b": b}))
    f = stack[-1][1]
    f["a"], f["b"] = f["b"], f["a"]   # 복사본만 바뀐다
    show("swap 안")
    stack.pop()

def bump(arr):                        # static void bump(int[] arr) { arr[0]++; }
    stack.append(("bump", {"arr": arr}))
    heap[arr][0] += 1                 # 복사된 참조가 같은 배열을 가리킨다
    show("bump 안")
    stack.pop()

def replace(arr):                     # arr = new int[]{0, 0}; 호출자에게는 영향이 없다
    stack.append(("replace", {"arr": arr}))
    stack[-1][1]["arr"] = new_array([0, 0])
    show("replace 안")
    stack.pop()

main = {"x": 1, "y": 2, "nums": new_array([7, 8])}
stack.append(("main", main))
show("호출 전")
swap(main["x"], main["y"])
bump(main["nums"])
replace(main["nums"])
show("호출 후")
assert (main["x"], main["y"]) == (1, 2) and heap[main["nums"]] == [8, 8]

def selection_sort(a):
    a, swaps, compares = list(a), 0, 0
    for i in range(len(a) - 1):
        m = i
        for j in range(i + 1, len(a)):
            compares += 1
            if a[j] < a[m]:
                m = j
        if m != i:
            a[i], a[m] = a[m], a[i]
            swaps += 1
        print(f"  i={i} 최솟값 위치 {m} -> {a}")
    return a, compares, swaps

result, compares, swaps = selection_sort(DATA)
print(f"선택 정렬: 비교 {compares}번, 교환 {swaps}번")
assert result == sorted(DATA) and compares == len(DATA) * (len(DATA) - 1) // 2

def factorial(n, depth=1):
    return (1, depth) if n <= 1 else (lambda r: (n * r[0], r[1]))(factorial(n - 1, depth + 1))

value, depth = factorial(5)
print(f"factorial(5) = {value}, 가장 깊을 때 프레임 {depth}개")
assert (value, depth) == (120, 5)
print("PASS swap 은 실패(1,2 그대로), bump 는 성공([8, 8]), 선택 정렬 비교 10번")
