# 4주차: 32비트 덧셈·뺄셈의 결과와 플래그(CF ZF SF OF), edx:eax 곱셈·나눗셈 (단순화한 모형)
M = 0xFFFFFFFF


def flags(a, b, r, cf, sub):
    of = ((a ^ b) & (a ^ r) if sub else (a ^ r) & (b ^ r)) >> 31 & 1
    return {"CF": cf, "ZF": int(r == 0), "SF": r >> 31, "OF": of}


def add32(a, b, carry=0):                 # add (carry=0), adc (carry=이전 CF)
    total = a + b + carry
    return total & M, flags(a, b, total & M, int(total > M), False)


def sub32(a, b, borrow=0):                # sub, cmp (결과를 버리면 cmp), sbb
    r = (a - b - borrow) & M
    return r, flags(a, b, r, int(a < b + borrow), True)


def signed(x):
    return x - (1 << 32) if x >> 31 else x


def div32(edx, eax, d):                   # div r32: edx:eax / d -> 몫 eax, 나머지 edx
    n = edx << 32 | eax
    if d == 0 or n // d > M:
        raise ZeroDivisionError("#DE 나눗셈 오류 (리눅스에서는 SIGFPE)")
    return n // d, n % d


def idiv32(n, d):                         # idiv: 몫은 0 쪽으로 버리고 나머지는 나뉘는 수의 부호
    q = abs(n) // abs(d) * (1 if (n < 0) == (d < 0) else -1)
    if not -2**31 <= q < 2**31:
        raise ZeroDivisionError("#DE 몫이 32비트에 들어가지 않는다")
    return q, n - q * d


CASES = [("add", 0x7FFFFFFF, 1), ("add", 0xFFFFFFFF, 1), ("sub", 0, 1),
         ("sub", 0x80000000, 1), ("cmp", 5, 5), ("cmp", 0xFFFFFFFF, 1)]
print("연산  a          b          결과        CF ZF SF OF   부호 없는 해석 / 부호 있는 해석")
table = {}
for op, a, b in CASES:
    r, f = add32(a, b) if op == "add" else sub32(a, b)
    table[op, a, b] = (r, "".join(str(f[k]) for k in ("CF", "ZF", "SF", "OF")))
    print(f"{op:<5} {a:#010x} {b:#010x} {r:#010x}   {f['CF']}  {f['ZF']}  {f['SF']}  {f['OF']}    {r} / {signed(r)}")
assert table["add", 0x7FFFFFFF, 1] == (0x80000000, "0011")   # 부호 있는 넘침: OF
assert table["add", 0xFFFFFFFF, 1] == (0, "1100")            # 부호 없는 넘침: CF
assert table["sub", 0, 1] == (0xFFFFFFFF, "1010")
assert table["sub", 0x80000000, 1] == (0x7FFFFFFF, "0001")
assert table["cmp", 0xFFFFFFFF, 1] == (0xFFFFFFFE, "0010")

lo, f = add32(0xFFFFFFFF, 1)              # 64비트 덧셈 0x1_ffffffff + 0x0_00000001 : add 뒤에 adc
hi, _ = add32(1, 0, f["CF"])
print(f"add/adc: 낮은 쪽 {lo:#010x} (CF={f['CF']}), 높은 쪽 {hi:#010x}")
assert (hi, lo) == (2, 0)

prod = 0x10000 * 0x10000                  # mul: 결과 64비트가 edx:eax 에 놓인다
print(f"mul 0x10000 * 0x10000 -> edx={prod >> 32:#x} eax={prod & M:#x}")
print("div  100 / 7  ->", div32(0, 100, 7), "   idiv -7 / 2 ->", idiv32(-7, 2))
assert (prod >> 32, prod & M) == (1, 0) and div32(0, 100, 7) == (14, 2) and idiv32(-7, 2) == (-3, -1)
for what, call in [("div 0", lambda: div32(0, 1, 0)), ("div 몫 넘침", lambda: div32(1, 0, 1)),
                   ("idiv INT_MIN / -1", lambda: idiv32(-2**31, -1))]:
    try:
        call()
        raise AssertionError("예외가 나야 한다")
    except ZeroDivisionError as e:
        print(f"{what:<18} -> {e}")
print("PASS 덧셈·뺄셈의 플래그 여섯 줄, adc 로 64비트 덧셈, mul/div/idiv 와 #DE 세 가지를 확인했다")
