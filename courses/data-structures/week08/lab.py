# 8주차 · 중간고사 복습 문제 검산기 (1~7주차)
SIZES = (16, 32, 64)                    # 문제 1: 입력 크기
POP_ORDERS = ([3, 2, 1, 4], [2, 1, 4, 3], [3, 1, 2, 4], [4, 1, 2, 3])   # 문제 2
PRE, INO = "ABDECF", "DBEACF"           # 문제 3: 전위·중위 순회
QUEUE_M, QUEUE_OPS = 5, "EEEDDEEED"     # 문제 4: 원형 큐 칸 수와 연산열 (E 넣기, D 꺼내기)

def loops(n):                           # 세 코드 조각의 실행 횟수
    a = sum(1 for i in range(n) for j in range(i))          # 이중 반복, j < i
    b, i = 0, 1
    while i < n:                                            # i 를 두 배씩
        i, b = i * 2, b + 1
    return a, b, n * b                                      # 셋째는 둘째를 n 번 반복

def stack_order_ok(order):              # 1, 2, ..., n 을 차례로 push 하며 이 순서로 pop 할 수 있는가
    stack, nxt = [], 1
    for want in order:
        while nxt <= want:
            stack.append(nxt)
            nxt += 1
        if stack.pop() != want:
            return False
    return True

def postorder(pre, ino):                # 전위의 첫 글자가 루트, 중위에서 그 왼쪽이 왼쪽 부분 트리
    if not pre:
        return ""
    k = ino.index(pre[0])
    return postorder(pre[1:k + 1], ino[:k]) + postorder(pre[k + 1:], ino[k + 1:]) + pre[0]

def queue_state(m, ops):                # 한 칸을 비워 두는 원형 큐
    front = rear = 0
    for op in ops:
        if op == "E" and (rear + 1) % m != front:
            rear = (rear + 1) % m
        elif op == "D" and front != rear:
            front = (front + 1) % m
    return front, rear, (rear - front + m) % m

print("문제 1    n   이중반복  두배씩  n*두배씩")
table = [loops(n) for n in SIZES]
for n, row in zip(SIZES, table):
    print(f"      {n:>4} {row[0]:>9} {row[1]:>6} {row[2]:>8}")
if SIZES == (16, 32, 64):
    assert table == [(120, 4, 64), (496, 5, 160), (2016, 6, 384)]
print(f"  n 이 16 -> 64 로 4배일 때 이중반복은 {table[2][0] / table[0][0]:.1f}배")

answers = [stack_order_ok(o) for o in POP_ORDERS]
for order, ok in zip(POP_ORDERS, answers):
    print(f"문제 2  pop 순서 {order}: {'가능' if ok else '불가능'}")
assert answers == [True, True, False, False]

post = postorder(PRE, INO)
print(f"문제 3  전위 {PRE}, 중위 {INO} -> 후위 {post}")
assert post == "DEBFCA"

state = queue_state(QUEUE_M, QUEUE_OPS)
print(f"문제 4  {QUEUE_M}칸 큐에 {QUEUE_OPS} -> front={state[0]} rear={state[1]} 크기={state[2]}")
assert state == (3, 1, 3)
print("PASS 복습 네 문제: 횟수 120/496/2016, 스택 순서 2개 가능, 후위 DEBFCA, 큐 (3, 1, 3)")
