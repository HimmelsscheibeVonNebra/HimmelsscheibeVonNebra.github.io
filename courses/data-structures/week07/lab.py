# 7주차 · 후위식으로 수식 트리를 만들고 네 가지 순회와 계산
from collections import deque
POSTFIX = "2 3 + 4 *"               # (2 + 3) * 4
OPS = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b}

class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

def expr_parse(text):               # 4주차 후위 계산과 같은데, 숫자 대신 노드를 쌓는다
    stack = []
    for tok in text.split():
        if tok in OPS:
            right, left = stack.pop(), stack.pop()
            stack.append(Node(tok, left, right))
        else:
            stack.append(Node(tok))
    return stack[0]

def count(t):
    return 0 if t is None else 1 + count(t.left) + count(t.right)
def height(t):                      # 간선 수로 센다: 빈 트리 -1, 잎 0
    return -1 if t is None else 1 + max(height(t.left), height(t.right))

def traverse(t, order, out):        # 세 순회는 "자기를 방문하는 줄"의 위치만 다르다
    if t is None:
        return out
    if order == "전위":
        out.append(t.value)
    traverse(t.left, order, out)
    if order == "중위":
        out.append(t.value)
    traverse(t.right, order, out)
    if order == "후위":
        out.append(t.value)
    return out

def level_order(t):                 # 큐에 노드를 넣는다
    out, q = [], deque([t])
    while q:
        node = q.popleft()
        out.append(node.value)
        q.extend(child for child in (node.left, node.right) if child)
    return out

def expr_eval(t):                   # 후위 순회: 두 자식을 먼저 계산한다
    if t.left is None:
        return int(t.value)
    return OPS[t.value](expr_eval(t.left), expr_eval(t.right))

def sideways(t, depth=0):           # 오른쪽 -> 자기 -> 왼쪽, 깊이만큼 들여쓴다
    if t is not None:
        sideways(t.right, depth + 1)
        print("    " * depth + t.value)
        sideways(t.left, depth + 1)

root = expr_parse(POSTFIX)
print(f"후위식 {POSTFIX} 의 트리 (왼쪽이 루트)")
sideways(root)
print(f"노드 수 {count(root)}, 높이 {height(root)}, 값 {expr_eval(root)}")
orders = {name: " ".join(traverse(root, name, [])) for name in ("전위", "중위", "후위")}
orders["레벨"] = " ".join(level_order(root))
for name, seq in orders.items():
    print(f"{name} 순회: {seq}")
if POSTFIX == "2 3 + 4 *":
    assert (count(root), height(root), expr_eval(root)) == (5, 2, 20)
    assert orders == {"전위": "* + 2 3 4", "중위": "2 + 3 * 4", "후위": "2 3 + 4 *", "레벨": "* + 4 2 3"}
assert orders["후위"] == POSTFIX and count(root) <= 2 ** (height(root) + 1) - 1 and height(None) == -1
assert expr_eval(expr_parse("8 3 -")) == 5 and count(None) == 0
print(f"PASS 수식 트리: 노드 {count(root)}개, 높이 {height(root)}, 값 {expr_eval(root)}, 후위 순회가 원래 후위식과 같음")
