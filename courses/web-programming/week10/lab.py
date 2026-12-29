# 10주차 · 상태 → 가상 DOM → diff → 패치 — 선언적 렌더링 라이브러리가 화면을 고치는 방식의 모형
import copy

def h(tag, props=None, *children):                   # 가상 노드: [태그, 속성, 자식들]. 글자는 문자열
    return [tag, props or {}, list(children)]

def view(state):                                     # 화면은 상태의 함수다
    left = sum(not t["done"] for t in state["todos"])
    return h("section", {},
             h("p", {"class": "count"}, f"남은 일 {left}개"),
             h("ul", {}, *[h("li", {"class": "done"} if t["done"] else {}, t["title"]) for t in state["todos"]]))

def diff(old, new, path=()):                         # 두 트리를 같은 자리끼리 비교해 패치 목록을 만든다
    if isinstance(old, str) or isinstance(new, str):
        return [] if old == new else [("REPLACE", path, new)]
    if old[0] != new[0]:
        return [("REPLACE", path, new)]
    patches = [("SET_PROP", path, (k, v)) for k, v in new[1].items() if old[1].get(k) != v]
    patches += [("DEL_PROP", path, k) for k in old[1] if k not in new[1]]
    for k in range(min(len(old[2]), len(new[2]))):
        patches += diff(old[2][k], new[2][k], path + (k,))
    patches += [("APPEND", path, child) for child in new[2][len(old[2]):]]
    patches += [("REMOVE_LAST", path, None)] * (len(old[2]) - len(new[2]))
    return patches

def apply(tree, patches):                            # 패치를 '실제 DOM' 역할의 트리에 적용한다
    tree = copy.deepcopy(tree)
    for op, path, payload in patches:
        parent, node = None, tree
        for k in path:
            parent, node = node, node[2][k]
        if op == "REPLACE":
            parent[2][path[-1]] = payload
        elif op == "SET_PROP":
            node[1][payload[0]] = payload[1]
        elif op == "DEL_PROP":
            del node[1][payload]
        elif op == "APPEND":
            node[2].append(payload)
        else:
            node[2].pop()
    return tree

def keyed_ops(old_keys, new_keys):                   # key 가 있으면 같은 key 의 노드를 재사용한다
    return ([("INSERT", k) for k in new_keys if k not in old_keys] + [("REMOVE", k) for k in old_keys if k not in new_keys])

def show(title, old_state, new_state):
    old, new = view(old_state), view(new_state)
    patches = diff(old, new)
    assert apply(old, patches) == new                # 패치만 적용해도 새 화면과 같아져야 한다
    print(f"{title}: 패치 {len(patches)}개")
    for op, path, payload in patches:
        print(f"   {op:<11} 위치 {list(path)!s:<10} {payload if payload is not None else ''}")
    return patches

def count_nodes(node):
    return 1 if isinstance(node, str) else 1 + sum(count_nodes(c) for c in node[2])

todos = [{"id": 1, "title": "예매", "done": False}, {"id": 2, "title": "결제", "done": False}, {"id": 3, "title": "발권", "done": False}]
s0 = {"todos": todos}
s1 = {"todos": [dict(t, done=t["done"] or t["id"] == 2) for t in todos]}             # 2번을 끝냄
s2 = {"todos": s1["todos"] + [{"id": 4, "title": "관람", "done": False}]}             # 맨 뒤에 추가
s3 = {"todos": [{"id": 5, "title": "알림", "done": False}] + s2["todos"]}             # 맨 앞에 추가
print(f"가상 노드 수: {count_nodes(view(s0))}개 (처음에는 전부 만든다)")
p1 = show("1) 2번 완료", s0, s1)
p2 = show("2) 맨 뒤에 추가", s1, s2)
p3 = show("3) 맨 앞에 추가(자리 비교)", s2, s3)
keyed = keyed_ops([t["id"] for t in s2["todos"]], [t["id"] for t in s3["todos"]])
print(f"   같은 변경을 key 로 비교하면 목록 연산 {len(keyed)}개: {keyed}")

assert count_nodes(view(s0)) == 10
assert p1 == [("REPLACE", (0, 0), "남은 일 2개"), ("SET_PROP", (1, 1), ("class", "done"))]
assert [op for op, _, _ in p2] == ["REPLACE", "APPEND"] and len(p3) == 8 and keyed == [("INSERT", 5)]
print("PASS 패치 수 2 · 2 · 8, 맨 앞 추가는 key 를 쓰면 목록 연산 1개")
