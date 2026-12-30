# 19주차 · TLS 의 서버 인증 단계 모형, 키 합의와 상대 확인, CRC 와 인증값의 차이
import hashlib
import hmac

P, G = 23, 5                                       # 손 계산용으로 아주 작은 공개값
CLIENT_SECRET, SERVER_SECRET, OTHER_SECRET = 4, 9, 7
TRUSTED = {"수업용 CA"}                            # 클라이언트가 신뢰하는 발급자
WANTED = "shop.example"                            # 접속하려던 이름
SERVER_KEY, OTHER_KEY = b"server-key", b"other-key"
MAC_KEY = b"session-key"
GENERATOR = "1011"                                 # 5주차의 CRC 생성 다항식


def sign(key, transcript):                         # 서명의 모형: 키를 가진 쪽만 만들 수 있는 값
    return hmac.new(key, repr(transcript).encode(), hashlib.sha256).hexdigest()


CHECKS = [                                         # 클라이언트가 차례로 확인하는 것
    ("발급자", lambda c: c["issuer"] in TRUSTED),
    ("이름", lambda c: c["name"] == WANTED),
    ("서명", lambda c: hmac.compare_digest(c["signature"], sign(c["key"], c["seen"]))),
]


def first_failure(case):
    return next((name for name, check in CHECKS if not check(case)), None)


def events(verified): return ['ClientHello', 'ServerHello'] + (['Finished', 'HTTP request'] if verified else ['certificate error'])


def remainder(bits):                               # 2를 법으로 하는 나눗셈의 나머지
    bits = [int(b) for b in bits]
    for i in range(len(bits) - len(GENERATOR) + 1):
        if bits[i]:
            for j, g in enumerate(GENERATOR):
                bits[i + j] ^= int(g)
    return "".join(map(str, bits[-len(GENERATOR) + 1:]))


client_pub, server_pub = pow(G, CLIENT_SECRET, P), pow(G, SERVER_SECRET, P)
other_pub = pow(G, OTHER_SECRET, P)                # 중간에서 바뀐 공개값
print(f"[1] 키 합의: 소수 {P}, 밑 {G}")
shared = pow(server_pub, CLIENT_SECRET, P), pow(client_pub, SERVER_SECRET, P)
print(f"  클라이언트가 {client_pub}, 서버가 {server_pub} 를 보냄 → 공유 비밀 {shared[0]}, {shared[1]}")
split = pow(other_pub, CLIENT_SECRET, P), pow(other_pub, SERVER_SECRET, P)
print(f"  양쪽이 받은 값이 {other_pub} 로 바뀜 → 두 끝의 비밀 {split[0]}, {split[1]} (계산은 정상으로 끝남)")

print(f"[2] 서버 인증: 접속하려던 이름 {WANTED}")
now, old = (client_pub, server_pub), (2, server_pub)     # 이번 교환의 기록과 예전 교환의 기록
good = dict(issuer="수업용 CA", name=WANTED, key=SERVER_KEY, seen=now, signature=sign(SERVER_KEY, now))
CASES = [                                          # (상황, 받은 값, 기대하는 첫 실패)
    ("정상", good, None),
    ("다른 이름의 유효한 인증서", dict(good, name="other.example", key=OTHER_KEY, signature=sign(OTHER_KEY, now)), "이름"),
    ("신뢰하지 않는 발급자", dict(good, issuer="모르는 CA", key=OTHER_KEY, signature=sign(OTHER_KEY, now)), "발급자"),
    ("공개값이 바뀐 교환", dict(good, seen=(client_pub, other_pub)), "서명"),
    ("예전 교환의 서명", dict(good, signature=sign(SERVER_KEY, old)), "서명"),
]
results = []
for title, case, _ in CASES:
    failed = first_failure(case)
    results.append(failed)
    print(f"  {title}: {'모두 통과' if failed is None else failed + ' 검사 실패'} → {events(failed is None)[-1]}")

print("[3] 전송어가 바뀌었을 때 CRC 와 인증값")
sent, pattern = "1101001", "0100111"
changed = "".join(str(int(a) ^ int(b)) for a, b in zip(sent, pattern))
tag = sign(MAC_KEY, sent)                          # 비밀키가 들어간 인증값
mac_ok = [hmac.compare_digest(tag, sign(MAC_KEY, word)) for word in (sent, changed)]
for word, ok in zip((sent, changed), mac_ok):
    print(f"  {word}: CRC 나머지 {remainder(word)}, 인증값 {'일치' if ok else '불일치'}")

assert events(True)[-1] == 'HTTP request' and events(False)[-1] == 'certificate error'
assert shared[0] == shared[1] == pow(G, CLIENT_SECRET * SERVER_SECRET, P)
for (title, _, expected), failed in zip(CASES, results):
    assert failed == expected, f"{title}: 기대 {expected}, 실제 {failed}"
assert remainder(sent) == remainder(changed) == "000" and mac_ok == [True, False]
print(f"PASS 공유 비밀 {shared[0]}, 사례 {len(CASES)}개 중 {results.count(None)}개만 HTTP 요청으로 진행")
