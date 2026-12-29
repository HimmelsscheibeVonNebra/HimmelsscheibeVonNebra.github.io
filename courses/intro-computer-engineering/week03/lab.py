# 3주차 실습: NAND에서 가산기까지, 그리고 피드백으로 1비트를 기억하는 래치
A_BITS, B_BITS = "0111", "0001"     # 바꿔 볼 4비트 덧셈
LATCH_INPUTS = [(1, 0), (0, 0), (0, 1), (0, 0)]   # (S, R) 순서열

def NAND(a, b): return 1 - (a & b)
def NOT(a): return NAND(a, a)
def AND(a, b): return NOT(NAND(a, b))
def OR(a, b): return NAND(NOT(a), NOT(b))
def XOR(a, b): return AND(OR(a, b), NAND(a, b))
def NOR(a, b): return NOT(OR(a, b))

def half_adder(a, b):
    return XOR(a, b), AND(a, b)              # (합 S, 자리올림 C)

def full_adder(a, b, cin):
    s1, c1 = half_adder(a, b)
    s, c2 = half_adder(s1, cin)
    return s, OR(c1, c2)

def ripple_add(a_bits, b_bits):
    """오른쪽 자리부터 전가산기를 이어 붙인다."""
    carry, out, trace = 0, "", []
    for a, b in zip(reversed(a_bits), reversed(b_bits)):
        s, cout = full_adder(int(a), int(b), carry)
        trace.append((a, b, carry, s, cout))
        out, carry = str(s) + out, cout
    return out, carry, trace

print("[1] 전가산기 진리표 (NAND만으로 구성)")
print("  A B Cin | S Cout")
for a in (0, 1):
    for b in (0, 1):
        for cin in (0, 1):
            s, cout = full_adder(a, b, cin)
            assert 2 * cout + s == a + b + cin
            print(f"  {a} {b}  {cin}  | {s}  {cout}")

print(f"[2] {A_BITS} + {B_BITS} 의 자리올림 추적 (오른쪽 자리부터)")
total, carry, trace = ripple_add(A_BITS, B_BITS)
for i, (a, b, cin, s, cout) in enumerate(trace):
    print(f"  자리 {i}: {a}+{b}+Cin {cin} → S={s} Cout={cout}")
print(f"  결과 {total}, 마지막 자리올림 {carry}")
assert int(total, 2) + (carry << len(A_BITS)) == int(A_BITS, 2) + int(B_BITS, 2)

def sr_latch(s, r, q, qn):
    """NOR 두 개의 교차 연결. 출력이 더 바뀌지 않을 때까지 반복한다."""
    for _ in range(4):
        new_q = NOR(r, qn)
        new_qn = NOR(s, new_q)
        if (new_q, new_qn) == (q, qn):
            break
        q, qn = new_q, new_qn
    return q, qn

print("[3] SR 래치: 입력을 0,0으로 돌려도 Q가 남는다")
q, qn, history = 0, 1, []
for s, r in LATCH_INPUTS:
    q, qn = sr_latch(s, r, q, qn)
    history.append(q)
    print(f"  S={s} R={r} → Q={q} Q'={qn}")

assert ripple_add("0111", "0001")[:2] == ("1000", 0)
assert [XOR(a, b) for a in (0, 1) for b in (0, 1)] == [0, 1, 1, 0]
assert LATCH_INPUTS != [(1, 0), (0, 0), (0, 1), (0, 0)] or history == [1, 1, 0, 0]
print("PASS 전가산기 8행, 4비트 덧셈, SR 래치의 기억 동작 확인")
