# 10주차 실습: 솔트를 넣은 느린 해시(PBKDF2), 엔트로피 계산, 일회용 코드
import hashlib
import hmac
import math

ITERATIONS = 1000                # 실습용으로 낮춘 값. 실제 서비스는 훨씬 크게 잡는다.
USERS = [("alice", "sunflower42", bytes.fromhex("a1b2c3d4e5f60718")),
         ("bob", "sunflower42", bytes.fromhex("0f1e2d3c4b5a6978"))]   # 솔트는 실제로는 secrets.token_bytes(16)
GUESSES_PER_SECOND = 10 ** 10    # 빠른 해시를 오프라인으로 추측하는 속도의 가정값


def pbkdf2(password, salt, iterations, length=32):
    """PBKDF2-HMAC-SHA256 의 첫 블록: U1 = HMAC(pw, salt||1), Ui = HMAC(pw, U(i-1)), 모두 XOR"""
    u = hmac.new(password, salt + (1).to_bytes(4, "big"), hashlib.sha256).digest()
    out = int.from_bytes(u, "big")
    for _ in range(iterations - 1):
        u = hmac.new(password, u, hashlib.sha256).digest()
        out ^= int.from_bytes(u, "big")
    return out.to_bytes(32, "big")[:length]


def check(password, salt, stored):
    return hmac.compare_digest(pbkdf2(password.encode(), salt, ITERATIONS), stored)


def entropy_bits(alphabet, length):
    """무작위로 고른 비밀번호의 엔트로피 = 길이 x log2(가짓수)"""
    return length * math.log2(alphabet)


def hotp(secret, counter, digits=6):
    """HMAC 기반 일회용 코드(RFC 4226)"""
    mac = hmac.new(secret, counter.to_bytes(8, "big"), hashlib.sha1).digest()
    offset = mac[-1] & 0x0F
    return f"{(int.from_bytes(mac[offset:offset + 4], 'big') & 0x7FFFFFFF) % 10 ** digits:0{digits}d}"


assert pbkdf2(b"password", b"salt", 1).hex().startswith("120fb6cffcf8b32c")      # 공개된 시험 벡터
print("사용자  솔트               저장되는 해시(앞 8바이트)")
table = {}
for user, password, salt in USERS:
    table[user] = (salt, pbkdf2(password.encode(), salt, ITERATIONS))
    print(f"{user:<6} {salt.hex()}  {table[user][1][:8].hex()}")
assert table["alice"][1] != table["bob"][1]          # 같은 비밀번호라도 솔트가 다르면 해시가 다르다
assert check("sunflower42", *table["alice"]) and not check("sunflower43", *table["alice"])
print("alice 로그인: 맞는 비밀번호", check("sunflower42", *table["alice"]), " 틀린 비밀번호", check("sunflower43", *table["alice"]))
print(f"추측 1회의 비용: 빠른 해시 1번 -> HMAC {ITERATIONS}번 (공격자의 속도가 1/{ITERATIONS}로 준다)")

print("\n만드는 방법                  엔트로피   빠른 해시 전수 조사  PBKDF2 적용 시")
rows = [("소문자 8자", 26, 8), ("94종 문자 8자", 94, 8), ("94종 문자 12자", 94, 12), ("7776단어 중 4개", 7776, 4)]
bits = {}
for name, alphabet, length in rows:
    bits[name] = entropy_bits(alphabet, length)
    seconds = 2 ** bits[name] / GUESSES_PER_SECOND
    print(f"{name:<16} {bits[name]:6.1f}비트  {seconds:12.3g}초  {seconds * ITERATIONS / 86400:12.3g}일")
assert [round(b, 1) for b in bits.values()] == [37.6, 52.4, 78.7, 51.7]

codes = [hotp(b"12345678901234567890", c) for c in range(3)]
print("\n일회용 코드(카운터 0, 1, 2):", codes)
assert codes == ["755224", "287082", "359152"]       # RFC 4226 의 시험 벡터
print("PASS 같은 비밀번호의 해시가 솔트마다 다름, 엔트로피 37.6/52.4/78.7/51.7비트, HOTP 시험 벡터 일치")
