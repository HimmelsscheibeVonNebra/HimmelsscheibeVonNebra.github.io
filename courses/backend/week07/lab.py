# 7주차 · 비밀번호 해시(PBKDF2), 서명된 토큰(JWT HS256), 역할·소유권 검사 (401 과 403)
import base64, hashlib, hmac, json

SECRET = b"dev-only-secret"       # 실제 서버에서는 환경 변수에서 읽는다
ROUNDS = 1000                     # 모형이라 작게 잡았다. 실제 서비스는 훨씬 큰 값을 쓴다
TOKEN_TTL = 1800                  # 30분
now = [1_000_000]                 # 시계 모형 (초)

def pbkdf2_sha256(password, salt, rounds):           # PBKDF2-HMAC-SHA256 의 첫 블록(32바이트)
    u = hmac.new(password, salt + b"\x00\x00\x00\x01", hashlib.sha256).digest()
    out = int.from_bytes(u, "big")
    for _ in range(rounds - 1):
        u = hmac.new(password, u, hashlib.sha256).digest()
        out ^= int.from_bytes(u, "big")
    return out.to_bytes(32, "big")

def hash_password(password, salt):                   # 저장 형식: 솔트$해시
    return salt.hex() + "$" + pbkdf2_sha256(password.encode(), salt, ROUNDS).hex()

def verify_password(password, stored):
    salt = bytes.fromhex(stored.split("$")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)

def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def sign(text):
    return b64(hmac.new(SECRET, text.encode(), hashlib.sha256).digest())

def make_token(sub, role):
    parts = [b64(json.dumps(p, separators=(",", ":")).encode())
             for p in ({"alg": "HS256", "typ": "JWT"}, {"sub": sub, "role": role, "exp": now[0] + TOKEN_TTL})]
    return ".".join(parts + [sign(".".join(parts))])

def current_user(token):                             # 실패하면 모두 401: "누구인지 모르겠다"
    if not token or token.count(".") != 2:
        return None
    head, body, signature = token.split(".")
    if not hmac.compare_digest(sign(head + "." + body), signature):
        return None
    payload = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    return payload if payload["exp"] > now[0] else None

# 솔트는 사용자마다 달라야 한다. 실제로는 os.urandom(16) 으로 만든다 (여기서는 결과를 고정하려고 상수)
USERS = {"admin@example.com": {"role": "admin", "pw": hash_password("stage-door", bytes.fromhex("a1" * 16))},
         "kim@example.com": {"role": "user", "pw": hash_password("stage-door", bytes.fromhex("b2" * 16))}}
RESERVATIONS = {10: "kim@example.com", 11: "lee@example.com"}

def login(email, password):
    user = USERS.get(email)
    return make_token(email, user["role"]) if user and verify_password(password, user["pw"]) else None

def create_show(token):                              # 관리자만
    user = current_user(token)
    return 401 if user is None else 403 if user["role"] != "admin" else 201

def cancel(token, reservation_id):                   # 본인 예매만
    user = current_user(token)
    return 401 if user is None else 403 if RESERVATIONS[reservation_id] != user["sub"] else 204

for email, user in USERS.items():
    print(f"{email:<18} {user['pw'][:32]}$…{user['pw'][-8:]}")
kim, admin = login("kim@example.com", "stage-door"), login("admin@example.com", "stage-door")
print("kim 토큰:", kim)
head, body, signature = kim.split(".")
forged = ".".join([head, b64(json.dumps({"sub": "kim@example.com", "role": "admin", "exp": now[0] + 9999}).encode()), signature])
codes = {"토큰 없이 공연 등록": create_show(None), "일반 사용자가 공연 등록": create_show(kim),
         "관리자가 공연 등록": create_show(admin), "역할을 고친 토큰": create_show(forged),
         "본인 예매 취소": cancel(kim, 10), "남의 예매 취소": cancel(kim, 11)}
now[0] += TOKEN_TTL                                   # 30분 뒤
codes["만료된 토큰"] = create_show(admin)
for label, code in codes.items():
    print(f"{label:<14} -> {code}")

assert USERS["admin@example.com"]["pw"] != USERS["kim@example.com"]["pw"]      # 같은 비밀번호, 다른 솔트
if hasattr(hashlib, "pbkdf2_hmac"):                   # 표준 라이브러리 구현과 같은 값인지 대조
    assert hashlib.pbkdf2_hmac("sha256", b"stage-door", bytes.fromhex("a1" * 16), ROUNDS).hex() == USERS["admin@example.com"]["pw"].split("$")[1]
assert login("kim@example.com", "wrong") is None and len(kim.split(".")[2]) == 43
assert list(codes.values()) == [401, 403, 201, 401, 204, 403, 401]
print("PASS 솔트별 해시가 다르고 상태 코드는 401·403·201·401·204·403·401")
