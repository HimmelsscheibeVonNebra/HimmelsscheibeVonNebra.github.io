# 15주차: 워치독 타임아웃, CRC-32 로 펌웨어 이미지를 검증하는 부트로더, A/B 슬롯 선택
WDT_TIMEOUT_MS = 100
LOOP_MS = [20, 30, 25, 40, 150, 20]        # 메인 루프 한 바퀴에 걸린 시간.  한 바퀴 끝에 워치독을 찬다
MAGIC = 0xB007AB1E                          # 이미지 헤더의 표식 (가상의 값)
POLY = 0xEDB88320                           # CRC-32 다항식(비트 반전 표현)


def crc32(data):
    crc = 0xFFFFFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ POLY if crc & 1 else crc >> 1
    return crc ^ 0xFFFFFFFF


def watchdog(loops, timeout):
    """마지막으로 찬 뒤 timeout 이 지나면 리셋.  (리셋 시각 또는 None, 찬 시각들)"""
    t, kicks = 0, []
    for cost in loops:
        if cost >= timeout:
            return t + timeout, kicks              # 이번 바퀴가 끝나기 전에 카운터가 0 이 된다
        t += cost
        kicks.append(t)
    return None, kicks


def make_image(version, payload):
    return {"magic": MAGIC, "version": version, "length": len(payload), "crc": crc32(payload), "payload": payload}


def valid(image):
    return (image["magic"] == MAGIC and image["length"] == len(image["payload"])
            and crc32(image["payload"]) == image["crc"])


def choose(slots):
    """유효한 슬롯 중 버전이 가장 높은 것으로 부팅한다.  없으면 부트로더에 머문다(None)."""
    ok = [(img["version"], name) for name, img in slots.items() if valid(img)]
    return max(ok)[1] if ok else None


reset_at, kicks = watchdog(LOOP_MS, WDT_TIMEOUT_MS)
print(f"워치독 {WDT_TIMEOUT_MS} ms: 찬 시각 {kicks} ms, 리셋 시각 {reset_at} ms")
print("루프가 모두 정상이면:", watchdog([20, 30, 25, 40, 60, 20], WDT_TIMEOUT_MS)[0])
print(f"CRC-32('123456789') = 0x{crc32(b'123456789'):08X}")
payload = bytes(range(64))
a, b = make_image(1, payload), make_image(2, bytes(range(1, 65)))
print(f"슬롯 A: v{a['version']} 길이 {a['length']} CRC 0x{a['crc']:08X}")
print(f"슬롯 B: v{b['version']} 길이 {b['length']} CRC 0x{b['crc']:08X}")
first = choose({"A": a, "B": b})
broken = dict(b, payload=bytes([b["payload"][0] ^ 0x04]) + b["payload"][1:])   # 갱신 중 비트 하나가 뒤집혔다
second = choose({"A": a, "B": broken})
third = choose({"A": dict(a, magic=0), "B": broken})
print(f"둘 다 정상 → {first} / B 의 비트 1개 손상(CRC 0x{crc32(broken['payload']):08X}) → {second} / 둘 다 손상 → {third}")

assert (reset_at, kicks) == (215, [20, 50, 75, 115])
assert crc32(b"123456789") == 0xCBF43926 and a["crc"] == 0x100ECE8C
assert (first, second, third) == ("B", "A", None) and not valid(broken)
print("PASS 150 ms 걸린 바퀴에서 215 ms 에 리셋, 비트 1개가 뒤집힌 슬롯 B 대신 슬롯 A 로 부팅한다")
