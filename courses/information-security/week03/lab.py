# 3주차 실습: 장난감 블록 암호로 보는 ECB와 CBC
import random

KEY = 2024          # 장난감 키. 16비트 블록의 치환표를 정한다.
IV = 0x5A5A         # CBC 초기화 벡터(실제로는 메시지마다 새로 뽑는다)
BITMAP = ["................................",
          "................................",
          "....########....################",
          "....########....################",
          "....########....################",
          "....########....################",
          "....########....################",
          "....########....################",
          "................................",
          "................................"]
N = 1 << 16         # 블록 값의 가짓수


def make_cipher(key):
    """키로 0~65535의 치환표를 만든다. 블록 암호는 키마다 정해지는 치환이다."""
    table = list(range(N))
    random.Random(key).shuffle(table)
    inverse = [0] * N
    for p, c in enumerate(table):
        inverse[c] = p
    return table, inverse


def to_blocks(rows):
    bits = "".join(rows).replace(".", "0").replace("#", "1")
    return [int(bits[i:i + 16], 2) for i in range(0, len(bits), 16)]


def show(title, blocks):
    print(title, f"(서로 다른 블록 {len(set(blocks))}개 / 전체 {len(blocks)}개)")
    for i in range(0, len(blocks), 2):
        print("   ", "".join(f"{b:016b}" for b in blocks[i:i + 2]).replace("0", ".").replace("1", "#"))


def ecb(blocks, E):
    return [E[p] for p in blocks]


def cbc(blocks, E, iv):
    out, prev = [], iv
    for p in blocks:
        prev = E[p ^ prev]          # 앞 암호 블록을 섞은 뒤 암호화
        out.append(prev)
    return out


def cbc_decrypt(blocks, D, iv):
    out, prev = [], iv
    for c in blocks:
        out.append(D[c] ^ prev)
        prev = c
    return out


E, D = make_cipher(KEY)
plain = to_blocks(BITMAP)
c_ecb, c_cbc = ecb(plain, E), cbc(plain, E, IV)
show("평문", plain)
show("ECB ", c_ecb)
show("CBC ", c_cbc)
print("평문 블록 0000, 0ff0, ffff 의 ECB 암호 블록:", [f"{E[b]:04x}" for b in (0x0000, 0x0FF0, 0xFFFF)])

assert len(set(c_ecb)) == len(set(plain)) == 3          # 같은 평문 블록 -> 같은 암호 블록
assert [D[c] for c in c_ecb] == plain
assert cbc_decrypt(c_cbc, D, IV) == plain
assert len(set(c_cbc)) == len(plain)                  # 같은 평문 블록도 위치마다 다른 암호 블록
same_iv = cbc(plain, E, IV) == c_cbc
other_iv = cbc(plain, E, IV ^ 1) != c_cbc
print("같은 IV로 다시 암호화하면 같은 암호문:", same_iv, " IV를 바꾸면 달라짐:", other_iv)
assert same_iv and other_iv
print(f"PASS ECB는 블록 {len(set(c_ecb))}종류로 무늬가 남고 CBC는 {len(set(c_cbc))}종류로 흩어진다")
