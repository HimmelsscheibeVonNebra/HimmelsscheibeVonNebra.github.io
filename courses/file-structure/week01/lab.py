# 1주차 · 블록 할당과 저장 장치 접근 비용 모형
from math import ceil

BLOCK_KIB = 4                      # 파일 시스템 블록 크기
FILES_KIB = [1, 4, 6, 9]           # 저장할 파일 크기
SEEK_MS = 8.0                      # 가정: HDD 평균 헤드 이동 시간
RPM = 7200                         # 가정: HDD 회전 속도
TRANSFER_MS = 0.05                 # 가정: 블록 하나를 옮기는 시간
SSD_READ_MS = 0.1                  # 가정: SSD 블록 하나 읽기 시간
N_BLOCKS = 100                     # 읽을 블록 수


def blocks_needed(size_kib, block_kib=BLOCK_KIB):
    return ceil(size_kib / block_kib)


print("파일(KiB)  블록 수  할당(KiB)  남는 공간(KiB)")
for size in FILES_KIB:
    n = blocks_needed(size)
    print(f"{size:8d} {n:8d} {n * BLOCK_KIB:9d} {n * BLOCK_KIB - size:13d}")
assert blocks_needed(6) == 2 and 2 * BLOCK_KIB - 6 == 2
assert blocks_needed(9) == 3

# HDD: 임의 접근은 블록마다 헤드 이동과 회전 대기를 치르고,
#      순차 접근은 처음 한 번만 치른 뒤 이어서 읽는다고 본다.
rotation_ms = 60_000 / RPM         # 한 바퀴 도는 시간
wait_ms = rotation_ms / 2          # 평균 회전 대기 = 반 바퀴
hdd_random = N_BLOCKS * (SEEK_MS + wait_ms + TRANSFER_MS)
hdd_sequential = SEEK_MS + wait_ms + N_BLOCKS * TRANSFER_MS
ssd_random = N_BLOCKS * SSD_READ_MS  # 헤드가 없으므로 위치에 따른 차이를 두지 않는다

print()
print(f"한 바퀴 {rotation_ms:.2f} ms, 평균 회전 대기 {wait_ms:.2f} ms")
print(f"HDD 임의 접근 {N_BLOCKS}블록: {hdd_random:8.2f} ms")
print(f"HDD 순차 접근 {N_BLOCKS}블록: {hdd_sequential:8.2f} ms")
print(f"SSD 임의 접근 {N_BLOCKS}블록: {ssd_random:8.2f} ms")
print(f"HDD 임의/순차 비율: {hdd_random / hdd_sequential:.1f}배")

assert RPM != 7200 or abs(wait_ms - 4.1667) < 1e-3
assert hdd_sequential <= hdd_random and ssd_random < hdd_random
print("PASS 블록 할당 4건과 HDD·SSD 접근 비용 모형")
