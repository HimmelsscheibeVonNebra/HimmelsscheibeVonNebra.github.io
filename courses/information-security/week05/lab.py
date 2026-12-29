# 5주차 실습: HMAC 검증, 상수 시간 비교, 길이 확장이 통하는 구조와 막는 구조
import hashlib
import hmac

KEY = b"shared-secret-key"
MESSAGE = b"amount=100&to=alice"
BLOCK = 64                       # SHA-256의 블록 크기(바이트)


def my_hmac(key, message):
    """HMAC(K, m) = H((K xor opad) || H((K xor ipad) || m))"""
    if len(key) > BLOCK:
        key = hashlib.sha256(key).digest()
    key = key.ljust(BLOCK, b"\x00")
    inner = hashlib.sha256(bytes(k ^ 0x36 for k in key) + message).digest()
    return hashlib.sha256(bytes(k ^ 0x5C for k in key) + inner).digest()


def naive_equal(a, b):
    """첫 불일치에서 멈추는 비교. 비교한 바이트 수가 곧 걸린 시간이다."""
    steps = 0
    for x, y in zip(a, b):
        steps += 1
        if x != y:
            return False, steps
    return len(a) == len(b), steps


tag = my_hmac(KEY, MESSAGE)
assert tag == hmac.new(KEY, MESSAGE, hashlib.sha256).digest()
print("HMAC-SHA256 태그 앞 8바이트:", tag[:8].hex())

print("\n받은 메시지             검증")
for received in (MESSAGE, b"amount=900&to=alice"):
    ok = hmac.compare_digest(my_hmac(KEY, received), tag)
    print(f"{received.decode():<22} {'통과' if ok else '거부'}")
assert not hmac.compare_digest(my_hmac(KEY, b"amount=900&to=alice"), tag)
assert not hmac.compare_digest(my_hmac(b"wrong-key", MESSAGE), tag)

print("\n추측한 태그가 맞은 앞 바이트 수 -> 단순 비교가 본 바이트 수")
steps_seen = []
for correct in (0, 1, 8, 31):
    guess = tag[:correct] + bytes(b ^ 0xFF for b in tag[correct:])
    steps_seen.append(naive_equal(guess, tag)[1])
    print(f"{correct:>4} -> {steps_seen[-1]}")
assert steps_seen == [1, 2, 9, 32]          # 시간이 맞은 길이를 알려 준다
print("hmac.compare_digest 는 불일치 위치와 무관하게 끝까지 비교한다")

# 장난감 Merkle-Damgard 해시(상태 2바이트, 블록 4바이트)로 보는 길이 확장
def toy_pad(length):
    pad = b"\x80"
    while (length + len(pad) + 1) % 4:
        pad += b"\x00"
    return pad + bytes([length])


def toy_hash(data, state=b"\x12\x34", already=0):
    data += toy_pad(already + len(data))
    for i in range(0, len(data), 4):
        state = hashlib.sha256(state + data[i:i + 4]).digest()[:2]
    return state


naive_tag = toy_hash(KEY + MESSAGE)                      # 나쁜 설계: 태그 = H(키 || 메시지)
glue = toy_pad(len(KEY + MESSAGE))
extra = b"&x=1"
continued = toy_hash(extra, state=naive_tag, already=len(KEY + MESSAGE + glue))   # 키 없이 계산
print("\nH(키||메시지) 태그", naive_tag.hex(), "에서 키 없이 이어 계산한 태그", continued.hex())
assert continued == toy_hash(KEY + MESSAGE + glue + extra)
print("HMAC 은 바깥 해시가 안쪽 결과를 한 번 더 감싸므로 이어 계산할 상태가 드러나지 않는다")
print("PASS HMAC 직접 구현이 표준 구현과 일치, 변조 거부, 단순 비교의 단계 수 1/2/9/32")
