# 16주차 · 기말 프로젝트 점검 — 관심 공연 앱의 핵심 흐름(상태 → 화면 → 저장 → 오프라인 동기화)을 모형으로 확인한다
import copy
import html
import json

def reducer(state, action):                          # 순수 함수: 옛 상태를 고치지 않고 새 상태를 돌려준다
    kind, payload = action
    shows = state["shows"]
    if kind == "add":
        shows = shows + [{"id": state["next_id"], "title": payload, "liked": False}]
        return {**state, "shows": shows, "next_id": state["next_id"] + 1}
    if kind == "like":
        return {**state, "shows": [dict(s, liked=not s["liked"]) if s["id"] == payload else s for s in shows]}
    if kind == "remove":
        return {**state, "shows": [s for s in shows if s["id"] != payload]}
    if kind == "filter":
        return {**state, "filter": payload}
    raise ValueError(kind)

def view(state):                                     # 상태 → HTML 문자열. 사용자 입력은 반드시 이스케이프한다
    visible = [s for s in state["shows"] if state["filter"] == "all" or s["liked"]]
    liked = {True: ' class="liked"', False: ""}
    items = "".join(f'<li data-id="{s["id"]}"{liked[s["liked"]]}>{html.escape(s["title"])}</li>' for s in visible)
    return f'<h1>관심 공연 {sum(s["liked"] for s in state["shows"])}/{len(state["shows"])}</h1><ul>{items}</ul>'

def route(path):                                     # 주소 → 상태의 필터 (새로 고침해도 같은 화면)
    return {"/": "all", "/liked": "liked"}.get(path, "all")

ACTIONS = [("add", "레미제라블"), ("add", "<script>alert(1)</script>"), ("add", "오페라의 유령"),
           ("like", 1), ("like", 3), ("remove", 2), ("add", "캣츠"), ("like", 3)]
ONLINE = [True, True, True, False, False, False, True, True]          # 행동마다의 네트워크 상태

state = {"shows": [], "next_id": 1, "filter": "all"}
storage, outbox, server, history = {}, [], [], []
print("행동                         화면 제목           보낼 것  서버 반영")
for action, online in zip(ACTIONS, ONLINE):
    old, before = state, copy.deepcopy(state)
    state = reducer(old, action)
    assert old == before                             # reducer 는 옛 상태를 고치지 않는다
    history.append(copy.deepcopy(state))
    storage["app"] = json.dumps(state, ensure_ascii=False)                    # 바뀔 때마다 저장
    outbox.append(action)
    if online:                                       # 온라인이면 밀린 것까지 순서대로 보낸다
        server += outbox
        outbox = []
    title = view(state).split("</h1>")[0][4:]
    print(f"{str(action):<34} {title:<14} {len(outbox):^7} {len(server):^9}")

restored = json.loads(storage["app"])                # 새로 고침: 저장소에서 되살린다
replayed = {"shows": [], "next_id": 1, "filter": "all"}
for action in server:                                # 서버가 받은 행동을 처음부터 다시 적용
    replayed = reducer(replayed, action)
page = view(history[1])
liked_page = view({**state, "filter": route("/liked")})
print("\n2번째 행동 직후의 화면:", page)
print("/liked 화면            :", liked_page)

CHECKS = {
    "상태가 같으면 화면이 같다": view(restored) == view(state),
    "새로 고침 뒤 상태 복원": restored == state,
    "입력한 태그가 실행되지 않는다": "<script>" not in page and "&lt;script&gt;" in page,
    "오프라인 행동이 순서대로 전송된다": server == ACTIONS and outbox == [],
    "서버 상태와 클라이언트 상태 일치": replayed["shows"] == state["shows"],
    "주소가 화면을 정한다": liked_page.count("<li") == 1 and view(state).count("<li") == 3,
}
for name, ok in CHECKS.items():
    print(f"  [{'O' if ok else 'X'}] {name}")
assert all(CHECKS.values()) and len(state["shows"]) == 3 and view(state).startswith("<h1>관심 공연 1/3</h1>")
print(f"PASS 점검 {sum(CHECKS.values())}/{len(CHECKS)} 항목 통과, 행동 {len(ACTIONS)}개 뒤 관심 공연 1/3")
