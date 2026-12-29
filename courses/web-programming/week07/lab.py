# 7주차 · 이벤트 루프(태스크 큐 + 마이크로태스크 큐)와 프로미스 체인 — 가짜 시계 위의 모형
import heapq
from collections import deque

clock, seq, tasks, micro, log = 0, 0, [], deque(), []

def set_timeout(fn, delay=0):                        # setTimeout: delay 뒤에 태스크 큐에 들어간다
    global seq
    seq += 1
    heapq.heappush(tasks, (clock + delay, seq, fn))

class Promise:
    def __init__(self):
        self.state, self.value, self.waiting = "pending", None, []
    def settle(self, state, value):
        if isinstance(value, Promise):               # 프로미스를 돌려주면 그 결과를 이어받는다
            return value.then(self.resolve, self.reject)
        self.state, self.value = state, value
        for job in self.waiting:
            micro.append(job)                        # 반응(then 콜백)은 마이크로태스크로 실행된다
    def resolve(self, value=None):
        self.settle("fulfilled", value)
    def reject(self, reason):
        self.settle("rejected", reason)
    def then(self, on_ok=None, on_error=None):
        child = Promise()
        def job():
            handler = on_ok if self.state == "fulfilled" else on_error
            if handler is None:                      # 처리기가 없으면 상태를 그대로 다음으로 넘긴다
                return child.settle(self.state, self.value)
            try:
                child.resolve(handler(self.value))
            except Exception as error:               # 처리기에서 던진 예외는 다음 프로미스의 거부가 된다
                child.reject(str(error))
        (self.waiting if self.state == "pending" else micro).append(job)
        return child

def resolved(value=None):                            # Promise.resolve(value)
    p = Promise()
    p.resolve(value)
    return p

def delay(ms, value):                                # 응답이 ms 뒤에 오는 fetch 의 모형
    p = Promise()
    set_timeout(lambda: p.resolve(value), ms)
    return p

def run(script):                                     # 스크립트 → 마이크로태스크 전부 → 태스크 하나 → 마이크로태스크 전부 → …
    global clock
    clock = 0
    log.clear()
    script()
    while True:
        while micro:
            micro.popleft()()
        if not tasks:
            return list(log)
        clock, _, fn = heapq.heappop(tasks)
        fn()

def fail(_):
    raise ValueError("서버 오류")

def script1():
    log.append("A")
    set_timeout(lambda: log.append("B"))
    resolved().then(lambda _: log.append("C")).then(lambda _: log.append("D"))
    micro.append(lambda: log.append("E"))            # queueMicrotask
    log.append("F")

def script2():
    (resolved(2).then(lambda x: log.append(f"then {x * 10}") or x * 10).then(fail)
     .then(lambda x: log.append("건너뜀")).then(None, lambda e: log.append(f"catch {e}") or "복구")
     .then(lambda v: log.append(f"최종 {v}")))

def script3():
    delay(300, "공연").then(lambda a: delay(200, "좌석")).then(lambda b: log.append(("순차", clock)))
    for ms, name in ((300, "공연"), (200, "좌석")):   # 기다리지 않고 둘 다 먼저 보낸다 (Promise.all 에 넘기는 경우)
        delay(ms, name).then(lambda value: log.append(("동시", clock, value)))

order = run(script1)
print("1) 실행 순서      :", " ".join(order))
chain = run(script2)
print("2) 프로미스 체인  :", " → ".join(chain))
timing = run(script3)
print("3) 요청 두 개(300ms, 200ms)")
for entry in timing:
    print(f"   {entry[0]} {entry[1]}ms", *entry[2:])

assert order == ["A", "F", "C", "E", "D", "B"]
assert chain == ["then 20", "catch 서버 오류", "최종 복구"]
assert timing == [("동시", 200, "좌석"), ("동시", 300, "공연"), ("순차", 500)]
print("PASS 순서 A F C E D B, 거부는 catch 까지 건너뛰어 복구, 순차 500ms 대 동시 300ms")
