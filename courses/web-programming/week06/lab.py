# 6주차 · DOM 이벤트 전파(캡처 → 타깃 → 버블)와 이벤트 위임 — dispatchEvent 가 하는 일의 모형
class Node:
    def __init__(self, name, parent=None, **data):
        self.name, self.parent, self.data, self.listeners = name, parent, data, []

    def add_event_listener(self, type_, handler, capture=False):
        self.listeners.append((type_, capture, handler))

    def path(self):                                  # 루트에서 자신까지
        return (self.parent.path() if self.parent else []) + [self]

    def closest(self, tag):                          # 자신부터 조상 쪽으로 올라가며 찾는다
        node = self
        while node is not None and node.data.get("tag") != tag:
            node = node.parent
        return node

class Event:
    def __init__(self, type_, target, bubbles=True):
        self.type, self.target, self.bubbles, self.stopped, self.current = type_, target, bubbles, False, None

    def stop_propagation(self):
        self.stopped = True

def dispatch(event):
    log, path = [], event.target.path()
    phases = [("캡처", n) for n in path[:-1]] + [("타깃", path[-1])]
    if event.bubbles:
        phases += [("버블", n) for n in reversed(path[:-1])]
    for phase, node in phases:
        if event.stopped:                            # 전파가 멈추면 다음 노드로 가지 않는다
            break
        event.current = node
        for type_, capture, handler in list(node.listeners):
            if type_ == event.type and (phase == "타깃" or capture == (phase == "캡처")):
                log.append(f"{phase}:{node.name}")
                handler(event)
    return log

def build():                                         # document > body > ul#menu > li ×3 > a > span
    document = Node("document")
    body = Node("body", document, tag="body")
    ul = Node("ul#menu", body, tag="ul")
    spans = []
    for k in (1, 2, 3):
        li = Node(f"li[{k}]", ul, tag="li", id=k)
        link = Node(f"a[{k}]", li, tag="a")
        spans.append(Node(f"span[{k}]", link, tag="span"))
    return document, body, ul, spans

noop = lambda event: None
document, body, ul, spans = build()
document.add_event_listener("click", noop, capture=True)
ul.add_event_listener("click", noop, capture=True)
ul.add_event_listener("click", noop)
spans[1].parent.add_event_listener("click", noop)    # a[2]
spans[1].add_event_listener("click", noop)
body.add_event_listener("click", noop)
normal = dispatch(Event("click", spans[1]))
print("span[2] 클릭         :", " → ".join(normal))

spans[1].parent.add_event_listener("click", lambda e: e.stop_propagation())
stopped = dispatch(Event("click", spans[1]))
print("a[2] 에서 전파 중단  :", " → ".join(stopped))
focus = dispatch(Event("focus", spans[1], bubbles=False))
ul.add_event_listener("focus", noop)
print("버블하지 않는 focus  :", dispatch(Event("focus", spans[1], bubbles=False)) or "ul 의 리스너는 불리지 않는다")

# 이벤트 위임: li 마다 리스너를 다는 대신 ul 하나에 달고 event.target.closest("li") 로 항목을 찾는다
document, body, ul, spans = build()
selected = []
ul.add_event_listener("click", lambda e: selected.append(e.target.closest("li").data["id"]))
for span in (spans[2], spans[0], spans[2].parent):   # span[3], span[1], a[3] 를 차례로 클릭
    dispatch(Event("click", span))
added = Node("span[4]", Node("a[4]", Node("li[4]", ul, tag="li", id=4), tag="a"), tag="span")
dispatch(Event("click", added))                      # 나중에 추가한 항목도 같은 리스너가 처리한다
print(f"위임: 리스너 {len(ul.listeners)}개로 선택된 항목 id {selected}")

assert normal == ["캡처:document", "캡처:ul#menu", "타깃:span[2]", "버블:a[2]", "버블:ul#menu", "버블:body"]
assert stopped == normal[:4] + ["버블:a[2]"] and focus == []
assert selected == [3, 1, 3, 4] and len(ul.listeners) == 1
print("PASS 클릭은 리스너 6개를 캡처 2 · 타깃 1 · 버블 3 순서로 불렀고, 위임 리스너 1개가 항목 4개를 처리했다")
