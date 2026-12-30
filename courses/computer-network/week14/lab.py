# 14주차 · 누적 ACK, 창의 크기와 이용률, 번호 공간의 한계
START, ARRIVALS = 100, [100, 101, 102, 105, 104, 103]     # 기대하는 첫 번호와 도착 순서
BITS_PER_FRAME, MBIT, DELAY_US = 8000, 10, 20000          # 프레임 크기, 전송률, 편도 전파 지연
WINDOWS = [1, 10, 50, 51, 60]
SEQ_BITS, SR_WINDOW = 2, 2                                # 번호 비트 수, 선택적 재전송의 창


def ack(start, received):            # 연속으로 받은 바이트의 다음 번호
    while start in received:
        start += 1
    return start


def utilization(n, t, d):            # 이론식 U = min(1, N·t / (t + 2d))
    return min(1, n * t / (t + 2 * d))


def simulate(n, t, d):               # 프레임마다 보내기 시작한 시각을 따라간다
    begin = []
    for i in range(3 * n + 1):
        previous_done = begin[-1] + t if begin else 0
        ack_back = begin[i - n] + t + 2 * d if i >= n else 0
        begin.append(max(previous_done, ack_back))
    return n * t / (begin[3 * n] - begin[2 * n])


def old_accepted(bits, n, receiver):  # N개를 모두 받았고 ACK 는 전부 사라져 0~N-1 이 재전송된다
    space = 2 ** bits
    waiting = {(n + i) % space for i in range(receiver)}
    return sorted(waiting & {i % space for i in range(n)})


print("[1] 도착할 때마다 보내는 누적 ACK")
received, acks = set(), []
for number in ARRIVALS:
    received.add(number)
    acks.append(ack(START, received))
    beyond = sorted(x for x in received if x > acks[-1])
    print(f"  도착 {number} → ACK {acks[-1]}, 공백 뒤에 보관 {beyond}")

t = BITS_PER_FRAME // MBIT           # 비트 ÷ (Mbit/s) = μs
print(f"[2] 직렬화 {t / 1000}ms, 편도 {DELAY_US / 1000}ms → t+2d = {(t + 2 * DELAY_US) / 1000}ms")
print("  창     이론식   시각 추적")
for n in WINDOWS:
    u, s = utilization(n, t, DELAY_US), simulate(n, t, DELAY_US)
    print(f"  {n:3d}  {u:8.2%}  {s:8.2%}")
    assert abs(u - s) < 1e-9
need = -(-(t + 2 * DELAY_US) // t)
print(f"  이용률 100%가 되는 최소 창: {need}개")

space = 2 ** SEQ_BITS
print(f"[3] 번호 {SEQ_BITS}비트(0~{space - 1}): 옛 번호를 새 데이터로 착각하는가")
print("  창   선택적 재전송   Go-Back-N")
limit = {"SR": 0, "GBN": 0}
for n in range(1, space + 1):
    sr, gbn = old_accepted(SEQ_BITS, n, n), old_accepted(SEQ_BITS, n, 1)
    print(f"  {n:2d}   {'착각 ' + str(sr) if sr else '안전'}   {'착각 ' + str(gbn) if gbn else '안전'}")
    limit["SR"], limit["GBN"] = (limit["SR"] if sr else n), (limit["GBN"] if gbn else n)
wrong = old_accepted(SEQ_BITS, SR_WINDOW, SR_WINDOW)
print(f"  고른 창 {SR_WINDOW}: 재전송된 옛 번호 중 새 데이터로 받는 것 {wrong}")

assert ack(100, {100, 101, 102, 105}) == 103 and ack(100, set(range(100, 106))) == 106
missing = set(range(START, max(ARRIVALS) + 2)) - received
assert acks[-1] == min(missing) and acks == sorted(acks)      # 첫 공백과 같고 줄지 않는다
assert simulate(need, t, DELAY_US) == 1 and (need == 1 or simulate(need - 1, t, DELAY_US) < 1)
assert limit == {"SR": space // 2, "GBN": space - 1}          # 2N ≤ 2^k, N+1 ≤ 2^k
assert not wrong, "옛 데이터를 새 데이터로 받아들인다"
print(f"PASS 최종 ACK {acks[-1]}, 최소 창 {need}, 최대 창 SR {limit['SR']}·GBN {limit['GBN']}")
