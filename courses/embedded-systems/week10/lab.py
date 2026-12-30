# 10주차: UART 프레임(시작 비트, 데이터 LSB 먼저, 패리티, 정지 비트)과 보율 분주 오차
BYTE = 0x41                # 보낼 문자 'A'
F_CLK = 16_000_000         # UART 에 들어오는 클록 (Hz)
OVERSAMPLE = 16            # 한 비트를 16번 샘플링한다
BAUDS = [9600, 115200]
LIMIT = 0.02               # 한쪽 보율 오차의 허용 기준 2 %
N_BYTES = 100


def frame(byte, parity=None):
    data = [(byte >> i) & 1 for i in range(8)]                 # LSB 가 먼저 나간다
    bits = [0] + data                                          # 시작 비트는 0
    if parity == "even":
        bits.append(sum(data) % 2)                             # 1 의 개수를 짝수로 맞춘다
    return bits + [1]                                          # 정지 비트는 1


def decode(bits):
    assert bits[0] == 0 and bits[-1] == 1, "프레임 오류"
    return sum(bit << i for i, bit in enumerate(bits[1:9]))


def divider(baud, fractional):
    ideal = F_CLK / (OVERSAMPLE * baud)
    div = round(ideal * 16) / 16 if fractional else round(ideal)     # 소수부 4비트가 있으면 1/16 단위
    actual = F_CLK / (OVERSAMPLE * div)
    return ideal, div, actual, (actual - baud) / baud


f8n1, f8e1 = frame(BYTE), frame(BYTE, "even")
print(f"0x{BYTE:02X} 8N1 :", "".join(map(str, f8n1)), f"({len(f8n1)}비트)")
print(f"0x{BYTE:02X} 8E1 :", "".join(map(str, f8e1)), f"({len(f8e1)}비트, 패리티 {f8e1[9]})")
print(f"수신 복원: 0x{decode(f8n1):02X}")
print("보율     분주 방식  이상 분주비  실제 분주비  실제 보율    오차     정지 비트에서 밀림  판정")
errors = {}
for baud in BAUDS:
    for fractional in (False, True):
        ideal, div, actual, err = divider(baud, fractional)
        errors[(baud, fractional)] = err
        drift = 9.5 * abs(err)                                 # 정지 비트 가운데는 9.5 비트 지점
        verdict = "사용 가능" if abs(err) <= LIMIT else "위험"
        print(f"{baud:>6}   {'소수' if fractional else '정수'}    {ideal:>9.4f} {div:>11.4f} {actual:>11.1f} {err:>8.2%} {drift:>10.3f} 비트      {verdict}")
ms = N_BYTES * len(f8n1) / 115200 * 1000
print(f"115200 보율 8N1 로 {N_BYTES} 바이트: {N_BYTES * len(f8n1)} 비트, {ms:.2f} ms (초당 {115200 // 10} 바이트)")

assert "".join(map(str, f8n1)) == "0100000101" and f8e1[9] == 0 and decode(f8n1) == BYTE
assert round(errors[(115200, False)] * 100, 2) == -3.55 and round(errors[(115200, True)] * 100, 2) == -0.08
assert round(errors[(9600, False)] * 100, 2) == 0.16 and round(ms, 2) == 8.68
print("PASS 'A' 는 0100000101 로 나가고, 115200 보율은 정수 분주 -3.55 %, 소수 분주 -0.08 % 다")
