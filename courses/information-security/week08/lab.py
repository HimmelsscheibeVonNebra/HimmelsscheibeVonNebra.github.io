# 8주차 실습: 작은 소수의 디피-헬먼, 중간자 모형, 서명으로 막기
P, G = 23, 5
ALICE_SECRET, BOB_SECRET, MALLORY_SECRET = 6, 15, 13
BOB_RSA = (3233, 17, 2753)      # 7주차의 장난감 RSA 키 (n, e, d). 앨리스는 (n, e) 를 미리 안다.


def public(secret):
    return pow(G, secret, P)


def shared(their_public, my_secret):
    return pow(their_public, my_secret, P)


def sign(value, key):
    n, _, d = key
    return pow(value, d, n)


def verify(value, signature, key):
    n, e, _ = key
    return pow(signature, e, n) == value


A, B = public(ALICE_SECRET), public(BOB_SECRET)
print(f"공개 매개변수 p={P}, g={G}")
print(f"앨리스: 비밀 {ALICE_SECRET} -> 보내는 값 A = {G}^{ALICE_SECRET} mod {P} = {A}")
print(f"밥    : 비밀 {BOB_SECRET} -> 보내는 값 B = {G}^{BOB_SECRET} mod {P} = {B}")
k_alice, k_bob = shared(B, ALICE_SECRET), shared(A, BOB_SECRET)
print(f"공유 비밀: 앨리스 {B}^{ALICE_SECRET} = {k_alice}, 밥 {A}^{BOB_SECRET} = {k_bob}")
assert (A, B, k_alice, k_bob) == (8, 19, 2, 2)

# p 가 작으면 엿들은 A 에서 비밀 지수를 전수 조사로 찾는다
found = next(x for x in range(1, P) if pow(G, x, P) == A)
print(f"전수 조사: {G}^x mod {P} = {A} 인 x = {found} ({found}번 시도)")
assert found == ALICE_SECRET

print("\n인증 없는 교환에 중간자가 끼어든 모형")
M = public(MALLORY_SECRET)                  # 맬러리가 A, B 대신 자기 값을 넘긴다
k_alice_m, k_bob_m = shared(M, ALICE_SECRET), shared(M, BOB_SECRET)
print(f"맬러리의 값 M = {M}")
print(f"앨리스가 계산한 비밀 {k_alice_m} = 맬러리가 A 로 계산한 비밀 {shared(A, MALLORY_SECRET)}")
print(f"밥이 계산한 비밀     {k_bob_m} = 맬러리가 B 로 계산한 비밀 {shared(B, MALLORY_SECRET)}")
assert k_alice_m == shared(A, MALLORY_SECRET) and k_bob_m == shared(B, MALLORY_SECRET)
assert k_alice_m != k_bob_m                 # 두 사람은 서로 다른 비밀을 갖고도 모른다
assert (M, k_alice_m, k_bob_m) == (21, 18, 7)

print("\n대책: 밥이 자기 값에 서명하고, 앨리스가 미리 아는 공개키로 검증")
sig = sign(B, BOB_RSA)
print(f"밥의 서명 sign({B}) = {sig}")
print(f"진짜 값 {B} 검증: {verify(B, sig, BOB_RSA)},  바꿔치기한 값 {M} 검증: {verify(M, sig, BOB_RSA)}")
assert verify(B, sig, BOB_RSA) and not verify(M, sig, BOB_RSA)
print(f"PASS A={A}, B={B}, 공유 비밀 {k_alice}; 중간자 모형에서는 {k_alice_m}과 {k_bob_m}로 갈리고 서명 검증이 막는다")
