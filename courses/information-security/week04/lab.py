# 4주차 실습: 해시의 쇄도 효과와 생일 충돌
import hashlib

MESSAGE = b"information security"
BITS = 16            # 잘라 쓸 해시 길이(비트). 충돌 실험용
TRIALS = 20


def h(data):
    return int.from_bytes(hashlib.sha256(data).digest(), "big")


def truncated(data, bits=BITS):
    return h(data) >> (256 - bits)


# 1. 쇄도 효과: 입력 1비트를 뒤집으면 출력 256비트 중 몇 비트가 바뀌는가
base = h(MESSAGE)
distances = []
for bit in range(len(MESSAGE) * 8):
    flipped = bytearray(MESSAGE)
    flipped[bit // 8] ^= 1 << (bit % 8)
    distances.append(bin(base ^ h(bytes(flipped))).count("1"))
print("뒤집은 비트  바뀐 출력 비트")
for bit in (0, 1, 2, 3):
    print(f"{bit:>8}     {distances[bit]}")
mean = sum(distances) / len(distances)
print(f"입력 비트 {len(distances)}개 평균 {mean:.1f} / 256, 최소 {min(distances)}, 최대 {max(distances)}")
assert 120 < mean < 136 and min(distances) > 90

# 2. 생일 충돌: 아무 두 입력이나 같은 해시가 되면 성공
print(f"\n{BITS}비트 해시의 충돌 찾기")
print("시도   첫 충돌까지 넣은 입력 수")
counts = []
for trial in range(TRIALS):
    seen, i = {}, 0
    while True:
        t = truncated(f"t{trial}-m{i}".encode())
        i += 1
        if t in seen:
            break
        seen[t] = i
    counts.append(i)
    if trial < 4:
        print(f"{trial:>3}    {i}")
average = sum(counts) / TRIALS
print(f"{TRIALS}회 평균 {average:.0f}개 (이론값 약 1.25 x 2^{BITS // 2} = {1.25 * 2 ** (BITS / 2):.0f})")
assert 200 < average < 450

# 3. 역상: 정해진 해시값과 같아지는 입력 찾기
target, tries = truncated(b"target"), 0
while truncated(f"guess-{tries}".encode()) != target:
    tries += 1
print(f"정해진 값 {target:#06x}에 맞는 입력을 찾기까지 {tries + 1}번 (기대 횟수 2^{BITS} = {2 ** BITS})")
assert tries + 1 > 10 * average / 2
print(f"PASS 쇄도 평균 {mean:.1f}비트, 충돌 평균 {average:.0f}개, 역상 {tries + 1}번")
