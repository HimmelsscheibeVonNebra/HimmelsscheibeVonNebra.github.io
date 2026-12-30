# 12주차: Q15 고정소수점 연산과 포화, ISR 과 main 사이의 링 버퍼
Q = 15                     # Q15: 16비트 부호 있는 정수로 -1 이상 1 미만을 나타낸다
SIZE = 8                   # 링 버퍼 크기 (2 의 거듭제곱).  한 칸은 비워 두므로 7개까지 담는다


def to_q15(x):
    return max(-32768, min(32767, round(x * (1 << Q))))


def to_float(q):
    return q / (1 << Q)


def sat16(v):
    return max(-32768, min(32767, v))              # 넘치면 끝값에 붙인다(포화)


def q15_mul(a, b):
    return sat16((a * b) >> Q)                     # 32비트로 곱한 뒤 15비트를 내린다


def wrap16(v):
    return (v + 32768) % 65536 - 32768             # 포화하지 않은 int16_t 덧셈의 결과


class Ring:
    def __init__(self):
        self.buf, self.head, self.tail, self.dropped = [0] * SIZE, 0, 0, 0

    def put(self, byte):                           # ISR 쪽: head 만 고친다
        nxt = (self.head + 1) & (SIZE - 1)
        if nxt == self.tail:
            self.dropped += 1                      # 가득 찼으면 버린다
            return False
        self.buf[self.head], self.head = byte, nxt
        return True

    def get(self):                                 # main 쪽: tail 만 고친다
        if self.head == self.tail:
            return None
        byte, self.tail = self.buf[self.tail], (self.tail + 1) & (SIZE - 1)
        return byte
    def count(self):
        return (self.head - self.tail) & (SIZE - 1)


half, quarter, tenth = to_q15(0.5), to_q15(0.25), to_q15(0.1)
print("값      Q15 정수   16진     되돌린 값")
for x, q in ((0.5, half), (0.25, quarter), (0.1, tenth), (-1.0, to_q15(-1.0))):
    print(f"{x:<6} {q:>8}   0x{q & 0xFFFF:04X}   {to_float(q):.6f}")
prod = q15_mul(half, quarter)
total, wrapped = sat16(to_q15(0.75) + half), wrap16(to_q15(0.75) + half)
print(f"0.5 * 0.25 = {prod} → {to_float(prod)}")
print(f"0.75 + 0.5 : 포화 {total} ({to_float(total):.5f}) / 포화 없이 {wrapped} ({to_float(wrapped):.2f})")
print(f"(-1) * (-1) = {q15_mul(-32768, -32768)}  (+1 은 나타낼 수 없어 32767 로 포화)")

ring, got = Ring(), []
for step, (who, n) in enumerate([("ISR", 5), ("main", 3), ("ISR", 6), ("main", 9)]):
    for i in range(n):
        if who == "ISR":
            ring.put(step * 16 + i)
        elif (byte := ring.get()) is not None:
            got.append(byte)
    print(f"{who:<4} {n}회 → head {ring.head}, tail {ring.tail}, 들어 있는 수 {ring.count()}, 버린 수 {ring.dropped}")
print("main 이 꺼낸 순서:", " ".join(f"{b:02X}" for b in got))

assert (half, quarter, tenth, prod) == (16384, 8192, 3277, 4096) and to_float(prod) == 0.125
assert (total, wrapped) == (32767, -24576) and q15_mul(-32768, -32768) == 32767
assert ring.dropped == 1 and len(got) == 10 and got == [0, 1, 2, 3, 4, 32, 33, 34, 35, 36]
print("PASS 0.5 * 0.25 = 4096(0.125), 0.75 + 0.5 는 32767 로 포화, 크기 8 링 버퍼는 7개까지 담고 1개를 버렸다")
