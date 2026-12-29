# 14주차 · 모바일 앱의 생명주기 상태 기계와 화면 스택 — 운영체제가 앱을 다루는 방식의 모형
TRANSITIONS = {                                      # (상태, 사건) → (다음 상태, 불리는 콜백)
    ("없음", "실행"): ("활성", ["생성", "시작", "재개"]),
    ("활성", "가림"): ("일시정지", ["일시정지"]),      # 권한 대화상자처럼 일부만 가려진 경우
    ("일시정지", "복귀"): ("활성", ["재개"]),
    ("활성", "홈"): ("정지", ["일시정지", "정지"]),    # 화면에서 완전히 사라진다
    ("정지", "복귀"): ("활성", ["재시작", "시작", "재개"]),
    ("정지", "시스템 종료"): ("없음", []),             # 메모리가 모자라면 콜백 없이 프로세스가 끝난다
    ("활성", "닫기"): ("없음", ["일시정지", "정지", "파괴"]),
}

class App:
    def __init__(self, save_on_stop):
        self.state, self.save_on_stop = "없음", save_on_stop
        self.memory, self.disk, self.log = {}, {}, []

    def on(self, event):
        self.state, callbacks = TRANSITIONS[(self.state, event)]
        for callback in callbacks:
            if callback == "생성":                   # 저장해 둔 상태가 있으면 되살린다
                self.memory = dict(self.disk)
            if callback == "정지" and self.save_on_stop:
                self.disk = dict(self.memory)        # 보이지 않게 될 때 저장한다
        if self.state == "없음":
            self.memory = {}                         # 프로세스가 끝나면 메모리의 상태는 사라진다
        self.log.append((event, self.state, callbacks))

def scenario(save_on_stop):
    app = App(save_on_stop)
    app.on("실행")
    app.memory["draft"] = "A열 7번"                   # 좌석을 고르던 중
    for event in ("가림", "복귀", "홈", "복귀", "홈", "시스템 종료", "실행"):
        app.on(event)
    return app

app = scenario(save_on_stop=True)
print(f"{'사건':<8} {'상태':<6} 콜백")
for event, state, callbacks in app.log:
    print(f"{event:<7} → {state:<6} {' → '.join(callbacks) or '(없음)'}")
lost = scenario(save_on_stop=False)
print(f"다시 실행한 뒤 고르던 좌석: 저장함 {app.memory.get('draft')!r} / 저장 안 함 {lost.memory.get('draft')!r}")

class Navigator:                                     # 화면 스택: 들어가면 push, 뒤로 가면 pop
    def __init__(self, root):
        self.stack = [root]

    def push(self, screen):
        self.stack.append(screen)

    def back(self):                                  # 맨 아래 화면에서 뒤로 가면 앱을 벗어난다
        if len(self.stack) == 1:
            return "앱을 벗어남"
        self.stack.pop()
        return self.stack[-1]

    def open_link(self, path):                       # 딥 링크: 중간 화면까지 쌓아 뒤로 가기가 자연스럽게 한다
        parts = path.strip("/").split("/")           # /shows/42/seats
        self.stack = ["목록", f"상세({parts[1]})"] + (["좌석 선택"] if parts[2:] == ["seats"] else [])

nav = Navigator("목록")
nav.push("상세(42)")
nav.push("좌석 선택")
print("\n화면 스택:", nav.stack)
backs = [nav.back(), nav.back(), nav.back()]
print("뒤로 세 번:", backs)
nav.open_link("/shows/7/seats")
linked = list(nav.stack)
print("알림에서 /shows/7/seats 열기 → 스택", linked, "→ 뒤로:", nav.back())

callbacks = [c for _, _, cs in app.log for c in cs]
assert [s for _, s, _ in app.log] == ["활성", "일시정지", "활성", "정지", "활성", "정지", "없음", "활성"]
assert len(callbacks) == 15 and callbacks.count("생성") == 2 and "파괴" not in callbacks
assert app.memory.get("draft") == "A열 7번" and lost.memory.get("draft") is None
assert backs == ["상세(42)", "목록", "앱을 벗어남"] and linked == ["목록", "상세(7)", "좌석 선택"] and nav.stack == ["목록", "상세(7)"]
print("PASS 사건 8개에 콜백 15번, 정지할 때 저장한 앱만 좌석을 되살렸고, 딥 링크는 화면 3개를 쌓았다")
