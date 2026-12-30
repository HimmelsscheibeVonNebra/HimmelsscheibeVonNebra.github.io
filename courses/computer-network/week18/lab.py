# 18주차 · 재생 버퍼의 마감, 토큰 버킷의 지연 상한, 배포 시간의 하한
ARRIVALS, INTERVAL = [5, 34, 46], 20             # 도착 시각(ms)과 생성 간격(ms)
START = 15                                       # 재생 시작 시각(ms)
STARTS = [5, 13, 14, 15, 100]
BUCKET, TOKEN_RATE, LINK_RATE = 8000, 50000, 100000   # 버킷(비트), 토큰 속도, 배정 속도(bit/s)
FILE, SERVER_UP, DOWN, PEER_UP = 1000, 50, 20, 5      # Mbit, Mbit/s
PEERS = [10, 100, 1000]


def late_packets(arrivals, start, interval):
    return sum(arrival > start + number * interval
               for number, arrival in enumerate(arrivals))


def earliest_start(arrivals, interval, allowed=0):    # 늦어도 되는 패킷 수를 뺀 최댓값
    need = sorted(a - i * interval for i, a in enumerate(arrivals))
    return need[-1 - allowed]


def bucket_queue(seconds):                       # 1ms 마다: 버스트 b 뒤에 토큰 속도로 계속 보낸다
    queue, longest = BUCKET, BUCKET
    for _ in range(int(seconds * 1000)):
        queue = max(0, queue + TOKEN_RATE / 1000 - LINK_RATE / 1000)
        longest = max(longest, queue)
    return longest


def distribute(n):                               # 서버 방식과 P2P 의 시간 하한(초)
    server = max(n * FILE / SERVER_UP, FILE / DOWN)
    p2p = max(FILE / SERVER_UP, FILE / DOWN, n * FILE / (SERVER_UP + n * PEER_UP))
    return server, p2p


print(f"[1] 재생 시작 {START}ms, 간격 {INTERVAL}ms")
for i, arrival in enumerate(ARRIVALS):
    deadline = START + i * INTERVAL
    print(f"  패킷 {i}: 도착 {arrival}, 마감 {deadline}, 도착-{INTERVAL}i = {arrival - i * INTERVAL}"
          f" → {'늦음' if arrival > deadline else f'여유 {deadline - arrival}ms'}")
print("  시작 시각별 늦은 패킷: " + ", ".join(f"{s}ms→{late_packets(ARRIVALS, s, INTERVAL)}개" for s in STARTS))
best = earliest_start(ARRIVALS, INTERVAL)
one = earliest_start(ARRIVALS, INTERVAL, 1)
print(f"  늦지 않는 가장 이른 시작 {best}ms, 하나를 포기하면 {one}ms")

print(f"[2] 토큰 버킷 b={BUCKET}비트, r={TOKEN_RATE}, 배정 속도 C={LINK_RATE}bit/s")
bound = BUCKET / LINK_RATE * 1000
waits = {s: bucket_queue(s) / LINK_RATE * 1000 for s in (0.1, 1, 10)}
for s, wait in waits.items():
    print(f"  {s}초 동안 가장 긴 대기 {wait:.0f}ms (상한 b/C = {bound:.0f}ms)")

print(f"[3] {FILE}Mbit 파일을 N명에게 나누는 시간의 하한")
for n in PEERS:
    server, p2p = distribute(n)
    print(f"  N={n:4d}: 서버만 {server:6.0f}초, P2P {p2p:4.0f}초")

assert late_packets([5, 34, 46], 5, 20) == 2
assert late_packets([5, 34, 46], 15, 20) == 0
scan = next(s for s in range(max(ARRIVALS) + 1) if late_packets(ARRIVALS, s, INTERVAL) == 0)
scan_one = next(s for s in range(max(ARRIVALS) + 1) if late_packets(ARRIVALS, s, INTERVAL) <= 1)
assert (best, one) == (scan, scan_one)           # 0ms 부터 1ms 씩 늘려 찾은 값과 같다
assert all(distribute(n)[1] <= max(FILE / PEER_UP, FILE / DOWN, FILE / SERVER_UP) for n in PEERS)
assert max(waits.values()) <= bound + 1e-9, "대기 시간이 b/C 를 넘었다"
print(f"PASS 가장 이른 재생 시작 {best}ms, 토큰 버킷의 대기는 {bound:.0f}ms 이하")
