# 2주차: postmaster 가 접속마다 백엔드를 띄우고, 백엔드는 메시지 루프를 도는 모형
MAX_CONNECTIONS = 3
EVENTS = [("connect", "c1"), ("connect", "c2"), ("Q", "c1", "SELECT 1"),
          ("connect", "c3"), ("connect", "c4"), ("X", "c2"),
          ("connect", "c4"), ("Q", "c4", "SELECT 2"), ("X", "c1")]


class Backend:                        # PostgresMain 의 메인 루프에 해당
    def __init__(self, pid, client):
        self.pid, self.client, self.queries, self.alive = pid, client, 0, True

    def handle(self, msg, payload=None):
        if msg == "Q":                # 단순 질의 메시지 → exec_simple_query
            self.queries += 1
            return f"backend {self.pid}: '{payload}' 실행 → ReadyForQuery"
        if msg == "X":                # 종료 메시지 → proc_exit
            self.alive = False
            return f"backend {self.pid}: 종료"


class Postmaster:                     # ServerLoop: 접속을 받고 자식의 종료를 거둔다
    def __init__(self):
        self.next_pid, self.children, self.rejected, self.log = 1001, {}, 0, []

    def connect(self, client):
        if len(self.children) >= MAX_CONNECTIONS:
            self.rejected += 1
            return f"postmaster: {client} 거절 (슬롯 {MAX_CONNECTIONS}개 모두 사용 중)"
        b = Backend(self.next_pid, client)   # BackendStartup → fork
        self.children[client] = b
        self.next_pid += 1
        return f"postmaster: {client} 접속 → fork backend {b.pid}"

    def dispatch(self, ev):
        if ev[0] == "connect":
            return self.connect(ev[1])
        b = self.children[ev[1]]
        line = b.handle(ev[0], ev[2] if len(ev) > 2 else None)
        if not b.alive:               # 자식 종료 → postmaster 가 슬롯을 회수
            del self.children[ev[1]]
            line += f" · postmaster: 자식 {b.pid} 회수, 남은 백엔드 {len(self.children)}"
        return line


pm = Postmaster()
for i, ev in enumerate(EVENTS, 1):
    print(f"{i:2d} {str(ev):32s} {pm.dispatch(ev)}")

alive = sorted((b.client, b.pid, b.queries) for b in pm.children.values())
print("남은 백엔드:", alive, "· 거절", pm.rejected, "건")
assert pm.rejected == 1
assert alive == [("c3", 1003, 0), ("c4", 1004, 1)]
assert pm.next_pid == 1005
print("PASS 접속 5번 중 4번 fork, 1번 거절, 종료 2번 뒤 백엔드 2개(pid 1003, 1004)")
