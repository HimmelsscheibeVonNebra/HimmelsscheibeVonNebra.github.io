# 14주차: IEEE 754 비트, x87 레지스터 스택, 정수 변환의 반올림, SSE 묶음 덧셈 (단순화한 모형)
import math
import struct


def bits32(x):                            # float 의 32비트: dd 1.0 이 메모리에 놓는 값
    return struct.unpack("<I", struct.pack("<f", x))[0]


def as_float(x):                          # 단정밀도로 한 번 저장했다 읽은 값
    return struct.unpack("<f", struct.pack("<f", x))[0]


print("1) 단정밀도 비트: 부호 1 | 지수 8 | 가수 23")
seen = {}
for x in (1.0, -2.5, 0.1, math.inf):
    b = bits32(x)
    sign, exp, frac = b >> 31, b >> 23 & 0xFF, b & 0x7FFFFF
    seen[x] = b
    print(f"   {x:>5}: {b:#010x}  바이트 {struct.pack('<f', x).hex(' ')}  부호 {sign} 지수 {exp} ({exp - 127:+d}) 가수 {frac:#08x}")
assert seen == {1.0: 0x3F800000, -2.5: 0xC0200000, 0.1: 0x3DCCCCCD, math.inf: 0x7F800000}
print(f"   0.1 을 float 로 저장했다 읽으면 {as_float(0.1)!r}")
assert as_float(0.1) != 0.1 and as_float(2.5) == 2.5

print("2) x87 스택으로 (1.5 + 2.25) * 4")
st = []                                   # st[0] 이 꼭대기(st0)
def fld(x): st.insert(0, x)               # 넣는다: 이전 st0 은 st1 이 된다
def faddp(): st[1] += st[0]; st.pop(0)    # st1 <- st1 + st0, 그리고 꺼낸다
def fmulp(): st[1] *= st[0]; st.pop(0)
def fstp(): return st.pop(0)              # st0 을 메모리에 저장하고 꺼낸다
for name, op, arg in [("fld 1.5", fld, 1.5), ("fld 2.25", fld, 2.25), ("faddp", faddp, None),
                      ("fld 4.0", fld, 4.0), ("fmulp", fmulp, None)]:
    op(arg) if arg is not None else op()
    print(f"   {name:<9} 스택(st0 부터) {st}")
result = fstp()
assert result == 15.0 and st == []


def to_int_nearest(x):                    # fistp, cvtss2si: 기본 반올림 방식 = 가장 가까운 짝수로
    return round(x)


def to_int_truncate(x):                   # fisttp, cvttss2si: 0 쪽으로 버림 (C 의 (int)x)
    return math.trunc(x)


print("3) 실수 -> 정수")
print("   값     가까운 짝수로  버림")
table = {x: (to_int_nearest(x), to_int_truncate(x)) for x in (2.5, 3.5, -2.5, 2.7, -2.7)}
for x, (near, cut) in table.items():
    print(f"   {x:>5} {near:>8} {cut:>10}")
assert table == {2.5: (2, 2), 3.5: (4, 3), -2.5: (-2, -2), 2.7: (3, 2), -2.7: (-3, -2)}


def addps(a, b):                          # xmm 레지스터 하나에 float 네 개: 같은 자리끼리 더한다
    return [as_float(x + y) for x, y in zip(a, b)]


print("4) addps 로 네 개씩 더하기")
data = [as_float(0.5 * i) for i in range(8)]           # 0.0, 0.5, ... 3.5
acc = addps(data[0:4], data[4:8])
total = as_float(as_float(acc[0] + acc[1]) + as_float(acc[2] + acc[3]))
print(f"   앞 묶음 {data[0:4]} + 뒤 묶음 {data[4:8]} = {acc}, 가로 합 {total}")
assert acc == [2.0, 3.0, 4.0, 5.0] and total == 14.0 == sum(data)
print("PASS float 네 값의 비트, x87 스택 계산 15.0, 반올림 두 방식, addps 묶음 합 14.0 을 확인했다")
