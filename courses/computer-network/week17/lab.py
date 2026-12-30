# 17주차 · 조건부 GET 과 304, 응답 시간, If-Match 로 막는 갱신 손실
RTT_MS, BODY_BYTES, MBIT = 40, 100000, 10
HISTORY = [('"v2"', "본문 A"), ('"v2"', "본문 A"), ('"v3"', "본문 B"), ('"v3"', "본문 B"), ('"v2"', "본문 A")]
STOCK, ORDERS = 10, [("A", 3), ("B", 2)]        # 처음 재고, 두 클라이언트가 뺄 양
USE_IF_MATCH = True


def get_status(current, supplied): return 304 if current == supplied else 200


def response_ms(status, body):                  # 열린 연결: 왕복 + (200 일 때만) 본문 전송
    return RTT_MS + (body * 8 / (MBIT * 1000) if status == 200 else 0)


def browse(history):                            # 가장 최근의 표현 하나만 저장하는 클라이언트
    tag, saved, log = None, None, []
    for current, body in history:
        status = get_status(current, tag)
        sent = tag
        if status == 200:
            tag, saved = current, body
        log.append((sent, current, status, saved, body))
    return log


class Server:                                   # 비교와 저장이 한 번에 일어난다고 둔다
    def __init__(self, stock):
        self.stock, self.version = stock, 2

    def put(self, stock, if_match=None):
        if if_match is not None and if_match != self.version:
            return 412
        self.stock, self.version = stock, self.version + 1
        return 200


def sell(server, orders):                       # 모두 먼저 읽고, 그다음 차례로 저장한다
    reads = {name: (server.stock, server.version) for name, _ in orders}
    waiting = list(orders)
    while waiting:
        name, amount = waiting.pop(0)
        stock, version = reads[name]
        status = server.put(stock - amount, version if USE_IF_MATCH else None)
        note = f"v{server.version}" if status == 200 else "다시 읽고 재시도"
        print(f"  {name}: {stock}-{amount}={stock - amount} 저장, 읽은 버전 v{version} → {status} ({note})")
        if status == 412:
            reads[name] = (server.stock, server.version)
            waiting.append((name, amount))
    return server.stock


print("[1] 조건부 GET 추적")
log = browse(HISTORY)
for n, (sent, current, status, shown, body) in enumerate(log, 1):
    print(f"  요청 {n}: If-None-Match {sent or '없음'} / 서버 {current} → {status}, 보여 준 것 {shown}")
codes = [entry[2] for entry in log]

print(f"[2] 응답 시간: 왕복 {RTT_MS}ms, {MBIT}Mbit/s")
for size in (BODY_BYTES, 2000):
    print(f"  본문 {size:6d}B: 200 → {response_ms(200, size):.1f}ms, 304 → {response_ms(304, size):.1f}ms")
total = sum(response_ms(code, BODY_BYTES) for code in codes)
always = len(codes) * response_ms(200, BODY_BYTES)
print(f"  위 {len(codes)}번의 합 {total:.0f}ms, 매번 200 이면 {always:.0f}ms")

print(f"[3] 재고 {STOCK} 에서 동시에 빼기, If-Match {'사용' if USE_IF_MATCH else '없음'}")
left = sell(Server(STOCK), ORDERS)
right = STOCK - sum(amount for _, amount in ORDERS)
print(f"  마지막 재고 {left}, 한 명씩 차례로 처리한 값 {right}")

assert get_status('"v2"', '"v2"') == 304
assert get_status('"v2"', '"v1"') == 200 and get_status('"v2"', None) == 200
tags = [None] + [tag for tag, _ in HISTORY]     # 바로 앞의 태그와 같을 때만 304 여야 한다
assert codes == [304 if a == b else 200 for a, b in zip(tags, tags[1:])]
assert all(shown == body for *_, shown, body in log), "304 를 받고 옛 본문을 보여 주었다"
assert left == right, "갱신 손실이 일어났다"
print(f"PASS 상태 코드 {codes}, 마지막 재고 {left}")
