# 9주차 실습: 인증서 체인 검증 모형 (장난감 RSA 서명)
import hashlib
from math import gcd

TODAY = 200                      # 오늘 날짜(일 번호)
HOST = "www.example.kr"


def keygen(p, q):
    n, phi = p * q, (p - 1) * (q - 1)
    e = next(e for e in range(3, phi, 2) if gcd(e, phi) == 1)
    return {"n": n, "e": e, "d": pow(e, -1, phi)}


def digest(cert, n):
    """서명 대상(주체, 발급자, 공개키, 유효 기간, CA 여부)의 해시를 n 보다 작게 줄인다."""
    body = "|".join(str(cert[k]) for k in ("subject", "issuer", "pub", "start", "end", "ca"))
    return int.from_bytes(hashlib.sha256(body.encode()).digest(), "big") % n


def issue(subject, key, issuer, issuer_key, start, end, ca):
    cert = {"subject": subject, "issuer": issuer, "pub": (key["n"], key["e"]), "start": start, "end": end, "ca": ca}
    cert["sig"] = pow(digest(cert, issuer_key["n"]), issuer_key["d"], issuer_key["n"])
    return cert


def validate(chain, host, today, trusted):
    """잎 -> 중간 -> 루트 순서의 체인을 검사하고 결과를 한 줄로 돌려준다."""
    if chain[0]["subject"] != host:
        return "거부: 이름 불일치"
    for cert, issuer in zip(chain, chain[1:] + [chain[-1]]):      # 루트는 자기 자신이 발급자
        if not cert["start"] <= today <= cert["end"]:
            return f"거부: {cert['subject']} 유효 기간 밖"
        if cert["issuer"] != issuer["subject"] or (cert is not issuer and not issuer["ca"]):
            return f"거부: {issuer['subject']} 는 {cert['subject']} 의 발급 CA 가 아님"
        n, e = issuer["pub"]
        if pow(cert["sig"], e, n) != digest(cert, n):
            return f"거부: {cert['subject']} 서명 불일치"
    if chain[-1] not in trusted:
        return "거부: 신뢰 저장소에 없는 루트"
    return "유효"


k_root, k_mid, k_leaf, k_evil = keygen(1009, 1013), keygen(1019, 1021), keygen(1031, 1033), keygen(1039, 1049)
root = issue("Root CA", k_root, "Root CA", k_root, 0, 3650, True)
mid = issue("Campus CA", k_mid, "Root CA", k_root, 0, 1825, True)
leaf = issue(HOST, k_leaf, "Campus CA", k_mid, 100, 465, False)
trusted = [root]

tampered = dict(leaf, pub=(k_evil["n"], k_evil["e"]))                 # 공개키만 바꿔치기
fake_root = issue("Root CA", k_evil, "Root CA", k_evil, 0, 3650, True)  # 이름만 같은 가짜 루트
fake_mid = issue("Campus CA", k_mid, "Root CA", k_evil, 0, 1825, True)
by_leaf = issue("login.example.kr", k_evil, HOST, k_leaf, 100, 465, False)  # 잎 인증서가 발급한 인증서

cases = [
    ("정상 체인", [leaf, mid, root], HOST, TODAY, "유효"),
    ("다른 호스트 이름", [leaf, mid, root], "mail.example.kr", TODAY, "거부: 이름 불일치"),
    ("만료 뒤 날짜", [leaf, mid, root], HOST, 500, f"거부: {HOST} 유효 기간 밖"),
    ("공개키 변조", [tampered, mid, root], HOST, TODAY, f"거부: {HOST} 서명 불일치"),
    ("가짜 루트", [leaf, fake_mid, fake_root], HOST, TODAY, "거부: 신뢰 저장소에 없는 루트"),
    ("잎이 발급", [by_leaf, leaf, mid, root], "login.example.kr", TODAY,
     f"거부: {HOST} 는 login.example.kr 의 발급 CA 가 아님"),
]
print(f"루트 공개키 {root['pub']}, 중간 CA 공개키 {mid['pub']}, 잎 서명값 {leaf['sig']}")
print("경우               결과")
for name, chain, host, today, expected in cases:
    result = validate(chain, host, today, trusted)
    print(f"{name:<12} {result}")
    assert result == expected, (name, result)
print("PASS 정상 체인 1개는 유효, 이름·기간·서명·루트·CA 여부가 어긋난 5개는 거부")
