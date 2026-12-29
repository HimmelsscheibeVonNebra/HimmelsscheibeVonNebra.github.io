# 13주차 실습: 디스크 요청 스케줄링과 입출력 시간 계산
HEAD = 53
QUEUE = [98, 183, 37, 122, 14, 124, 65, 67]          # 도착 순서대로의 실린더 번호
LAST = 199                                           # 실린더 0 ~ 199
RPM, SEEK_MS, RATE_MB_S, REQUEST_KB = 7200, 4.0, 100, 4      # 입출력 시간 계산에 쓰는 가정


def fcfs(head, queue):
    return list(queue)


def sstf(head, queue):
    pending, order = list(queue), []
    while pending:
        nxt = min(pending, key=lambda c: abs(c - head))       # 지금 위치에서 가장 가까운 요청
        pending.remove(nxt)
        order.append(nxt)
        head = nxt
    return order


def scan(head, queue):                                # 0 쪽으로 끝까지 간 뒤 방향을 바꾼다
    down = sorted((c for c in queue if c <= head), reverse=True)
    return down + [0] + sorted(c for c in queue if c > head)


def look(head, queue):                                # 마지막 요청에서 바로 방향을 바꾼다
    return [c for c in scan(head, queue) if c in queue]


def c_scan(head, queue):                              # 위쪽으로만 서비스하고 0 으로 되돌아간다
    up = sorted(c for c in queue if c >= head)
    return up + [LAST, 0] + sorted(c for c in queue if c < head)


def distance(head, path):
    total = 0
    for cylinder in path:
        total, head = total + abs(cylinder - head), cylinder
    return total


totals = {}
for policy in (fcfs, sstf, scan, look, c_scan):
    path = policy(HEAD, QUEUE)
    totals[policy.__name__] = distance(HEAD, path)
    print(f"{policy.__name__:6} {HEAD} → {' → '.join(map(str, path))} | 이동 {totals[policy.__name__]}")

rotation_ms = 60_000 / RPM                            # 한 바퀴 도는 시간
transfer_ms = REQUEST_KB / (RATE_MB_S * 1000) * 1000
io_ms = SEEK_MS + rotation_ms / 2 + transfer_ms       # 탐색 + 평균 회전 지연 + 전송
print(f"한 바퀴 {rotation_ms:.2f} ms, 평균 회전 지연 {rotation_ms / 2:.2f} ms, 전송 {transfer_ms:.2f} ms")
print(f"임의 접근 요청 1건 {io_ms:.2f} ms → 초당 약 {1000 / io_ms:.0f}건")
assert totals == {"fcfs": 640, "sstf": 236, "scan": 236, "look": 208, "c_scan": 382}
assert round(io_ms, 2) == 8.21 and round(1000 / io_ms) == 122
print("PASS 헤드 이동 FCFS 640, SSTF 236, SCAN 236, LOOK 208, C-SCAN 382")
