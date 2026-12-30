# 4주차 · add8.c 의 짝: 8비트 덧셈을 비트마다 추적하고 두 플래그를 65536쌍 전부에서 검사한다
ADDS = [(127, 1), (255, 1), (128, 128), (42, 17)]    # add8.c 와 같은 입력
SUBS = [(20, 50), (50, 20)]                          # a − b 로 계산할 쌍
TRACE = (127, 1)                                     # 비트별로 보여 줄 덧셈
SUB_CARRY_IN = 1                                     # 뺄셈에서 비트 0 으로 넣는 올림


def signed(bits):
    return bits - 256 if bits & 128 else bits


def full_adder(x, y, c):                 # 비트마다 따로 계산하므로 긴 정수에도 그대로 쓴다
    return x ^ y ^ c, (x & y) | (c & (x ^ y))


def ripple(xs, ys, carry):               # 비트 0 부터 올림을 넘긴다. 결과: 합 비트 8개, 올림 c0~c8
    sums, carries = [], [carry]
    for x, y in zip(xs, ys):
        s, carry = full_adder(x, y, carry)
        sums.append(s)
        carries.append(carry)
    return sums, carries


def overflow_flag(carries):              # 비트 7 로 들어온 올림과 나간 올림이 다르면 넘침
    return carries[7] ^ carries[8]


def to_bits(value):
    return [value >> k & 1 for k in range(8)]


def add8(a, b, carry=0):
    sums, carries = ripple(to_bits(a), to_bits(b), carry)
    return sum(s << k for k, s in enumerate(sums)), carries


a, b = TRACE
result, carries = add8(a, b)
print(f"[1] {a} + {b} 의 비트별 추적\n    비트  a b 들어온 올림  합 나간 올림")
for k in range(8):
    print(f"     {k}    {a >> k & 1} {b >> k & 1}      {carries[k]}       {result >> k & 1}      {carries[k + 1]}")
print(f"    c7={carries[7]}, c8={carries[8]} → 올림 {carries[8]}, 오버플로 c7 XOR c8 = {overflow_flag(carries)}")

print("[2] 덧셈과 뺄셈 (뺄셈은 b 를 뒤집고 1 을 더한다)")
for op, pairs in (("+", ADDS), ("-", SUBS)):
    for a, b in pairs:
        r, c = add8(a, b) if op == "+" else add8(a, b ^ 255, SUB_CARRY_IN)
        print(f"    {a:3d} {op} {b:3d} = {r:08b}  부호 없음 {r:3d}  부호 있음 {signed(r):4d}  올림 {c[8]}  오버플로 {overflow_flag(c)}")

# 모든 쌍: i = 256a + b 번째 쌍의 비트를 65536비트 정수의 i 번째 자리에 두고 전가산기를 한꺼번에 돌린다.
ALL = (1 << 65536) - 1
index_bit = [ALL ^ ALL // ((1 << (1 << k)) + 1) for k in range(16)]     # i 의 k 번 비트가 1 인 자리들
B, A = index_bit[:8], index_bit[8:]


def plane(truth):                        # 쌍 순서대로 나온 참·거짓을 같은 자리 배치로 모은다
    return int("".join("1" if t else "0" for t in truth)[::-1], 2)


N = range(256)
S = [signed(v) for v in N]
CHECKS = {
    "a + b": (ripple(A, B, 0)[1], (a + b > 255 for a in N for b in N), (a + b for a in S for b in S)),
    "a - b": (ripple(A, [ALL ^ y for y in B], ALL * SUB_CARRY_IN)[1],
              (a >= b for a in N for b in N), (a - b for a in S for b in S)),
}
print("[3] 65536쌍의 플래그를 정수 산술과 비교\n    연산    올림  오버플로  둘 다  불일치(올림, 오버플로)")
for name, (c, carry_truth, exact) in CHECKS.items():
    c8, v = c[8], overflow_flag(c)
    bad_c, bad_v = c8 ^ plane(carry_truth), v ^ plane(not -128 <= x <= 127 for x in exact)
    print(f"    {name}  {c8.bit_count():5d}    {v.bit_count():5d}  {(c8 & v).bit_count():5d}  {bad_c.bit_count():5d}, {bad_v.bit_count():5d}")
    assert bad_c == bad_v == 0, f"{name}: 정수 산술과 플래그가 다른 쌍이 있다"
assert add8(127, 1)[0] == 128 and add8(20, 50 ^ 255, 1)[0] == 226
print("PASS 65536쌍의 덧셈·뺄셈에서 올림과 오버플로(c7 XOR c8)가 정수 산술과 일치")
