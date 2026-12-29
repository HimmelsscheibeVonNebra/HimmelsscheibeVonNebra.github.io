# 6주차 · 단순 연결 리스트의 삽입·삭제·뒤집기와 이중 원형 리스트
VALUES = ["A", "B", "C"]            # 뒤집을 리스트의 값

class Node:
    def __init__(self, value, next=None):
        self.value, self.next, self.prev = value, next, None

def to_list(head):                  # 처음부터 None 까지 따라간다
    out, cur = [], head
    while cur is not None:
        out.append(cur.value)
        cur = cur.next
    return out

def push_front(head, value):        # 새 머리를 돌려준다 (C 에서는 Node **head 로 받는다)
    return Node(value, head)

def insert_after(node, value):
    new = Node(value)
    new.next = node.next            # 1) 새 노드가 뒷부분을 먼저 잡는다
    node.next = new                 # 2) 앞 노드가 새 노드를 가리킨다
def erase_after(node):
    node.next = node.next.next

def reverse(head):
    prev, cur = None, head
    while cur is not None:
        nxt = cur.next              # 뒷부분을 잃지 않게 먼저 기억한다
        cur.next = prev             # 화살표 방향을 바꾼다
        prev, cur = cur, nxt
        print(f"  뒤집힌 쪽 {to_list(prev)}  남은 쪽 {to_list(cur)}")
    return prev

def ring_append(dummy, value):      # 더미 노드가 있는 이중 원형 리스트의 맨 뒤에 넣는다
    node = Node(value)
    node.prev, node.next = dummy.prev, dummy
    dummy.prev.next = node
    dummy.prev = node
    return node

def ring_unlink(node):              # 앞 노드를 찾지 않고 자기 자신을 뗀다
    node.prev.next = node.next
    node.next.prev = node.prev

def ring_walk(dummy, forward=True):
    out, cur = [], dummy.next if forward else dummy.prev
    while cur is not dummy:
        out.append(cur.value)
        cur = cur.next if forward else cur.prev
    return out

head = push_front(push_front(None, 3), 1)
insert_after(head, 2)
after_insert = to_list(head)
erase_after(head)
print(f"맨 앞에 3, 1 삽입 후 1 뒤에 2 -> {after_insert}, 다시 1 뒤를 삭제 -> {to_list(head)}")
assert after_insert == [1, 2, 3] and to_list(head) == [1, 3] and to_list(None) == []
head = None
for v in reversed(VALUES):
    head = push_front(head, v)
first = head
head = reverse(head)
assert to_list(head) == VALUES[::-1] and first.next is None    # 값을 옮긴 것이 아니라 노드의 연결이 바뀌었다
dummy = Node(None)
dummy.next = dummy.prev = dummy
a, b, c = (ring_append(dummy, v) for v in "ABC")
ring_unlink(b)
print(f"원형 리스트에서 B 제거: 앞으로 {ring_walk(dummy)}, 뒤로 {ring_walk(dummy, False)}")
assert ring_walk(dummy) == ["A", "C"] and ring_walk(dummy, False) == ["C", "A"] and a.next is c and c.prev is a
print(f"PASS 삽입 [1, 2, 3] · 뒤집기 {to_list(head)} (반복 {len(VALUES)}번) · 원형 리스트 A, C / C, A")
