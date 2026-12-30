# 4주차 · 동기식 TDM 의 슬롯과 저장 후 전달의 파이프라이닝
INPUTS = ["A", "B", "C"]                  # 슬롯을 예약한 입력
ACTIVE = {"A", "B", "C"}                  # 실제로 보낼 데이터가 있는 입력
SLOT_BITS, FRAMES_PER_SECOND = 8, 1000    # 1ms 마다 프레임 하나
LINK_MS = [1, 1]                          # 링크별 직렬화 시간 (ms)
PACKETS = 2
MESSAGE, HEADER, PATH_LINKS, BPS = 100_000, 160, 5, 1_000_000   # 패킷 크기 비교용
SIZES = [200, 1000, 2000, 5000, 10_000, 100_000]                # MESSAGE 의 약수


def completion_time(links, packets, slot_time):
    return (links + packets - 1) * slot_time


def store_and_forward(link_ms, packets):  # finish[i][j] = 패킷 i 가 링크 j 를 다 통과한 시각
    finish = []
    for i in range(packets):
        row = []
        for j, ms in enumerate(link_ms):
            arrived = row[j - 1] if j else 0             # 앞 링크에서 패킷을 모두 받은 시각
            idle = finish[i - 1][j] if i else 0          # 앞 패킷이 이 링크를 비운 시각
            row.append(max(arrived, idle) + ms)
        finish.append(row)
    return finish


def message_ms(size):                     # 데이터 size 비트씩 나눌 때의 완료 시간 (ms)
    return (PATH_LINKS - 1 + MESSAGE / size) * (size + HEADER) / BPS * 1000


line_rate = len(INPUTS) * SLOT_BITS * FRAMES_PER_SECOND
print(f"TDM 회선 {line_rate} bit/s, 입력 하나에 {SLOT_BITS * FRAMES_PER_SECOND} bit/s")
used = 0
for n in range(1, 4):
    slots = [f"{name}{n}" if name in ACTIVE else "--" for name in INPUTS]
    used += len(INPUTS) - slots.count("--")
    print(f"  프레임 {n}: | " + " | ".join(slots) + " |")
print(f"  슬롯 이용률 {used}/{3 * len(INPUTS)} = {used / (3 * len(INPUTS)):.1%}")
assert used == 3 * len(ACTIVE & set(INPUTS))

print(f"\n저장 후 전달: 링크 {LINK_MS} ms, 패킷 {PACKETS}개")
finish = store_and_forward(LINK_MS, PACKETS)
for i, row in enumerate(finish):
    cells = "  ".join(f"링크{j + 1} {end - ms:2d}~{end:2d}" for j, (end, ms) in enumerate(zip(row, LINK_MS)))
    waits = sum(row[j] - LINK_MS[j] - row[j - 1] for j in range(1, len(row)))
    print(f"  패킷 {i + 1}: {cells}   중간 대기 {waits}ms")
done = finish[-1][-1]
serial = sum(LINK_MS) * PACKETS
print(f"  완료 {done}ms (한 패킷씩 끝까지 보낸 뒤 다음을 보내면 {serial}ms)")
assert done == sum(LINK_MS) + (PACKETS - 1) * max(LINK_MS)     # 가장 느린 링크가 간격을 정한다
if len(set(LINK_MS)) == 1:
    assert done == completion_time(len(LINK_MS), PACKETS, LINK_MS[0])

print(f"\n메시지 {MESSAGE}비트, 헤더 {HEADER}비트, 링크 {PATH_LINKS}개")
for size in SIZES:
    count = MESSAGE // size
    ms = (size + HEADER) / BPS * 1000
    print(f"  데이터 {size:6d}비트 × {count:3d}개: {message_ms(size):7.2f} ms (헤더 합계 {count * HEADER}비트)")
    assert abs(store_and_forward([ms] * PATH_LINKS, count)[-1][-1] - message_ms(size)) < 1e-6
best = min(SIZES, key=message_ms)
print(f"  가장 빠른 크기 {best}비트, 식 √(Mh/(k-1)) = {(MESSAGE * HEADER / (PATH_LINKS - 1)) ** 0.5:.0f}비트")

assert 3 * 8 * 1000 == 24000
assert completion_time(2, 2, 1) == 3 and completion_time(3, 4, 1) == 6
print(f"PASS TDM {line_rate} bit/s 와 저장 후 전달 {done}ms 를 단계별 계산과 식으로 확인했다")
