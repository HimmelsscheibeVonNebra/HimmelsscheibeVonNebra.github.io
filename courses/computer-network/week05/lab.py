# 5주차 · CRC: XOR 나눗셈으로 전송어를 만들고 오류를 찾는다
DATA, DATA_BITS = 0b1101, 4               # 데이터와 그 길이
generator = 0b1011                        # 생성 다항식 x³ + x + 1
ERROR = 0b0001000                         # 전송 중 뒤집힐 자리 (1 인 자리가 뒤집힌다)


def remainder(bits, polynomial, trace=False):
    width = bits.bit_length()
    if trace:
        print(f"  {bits:0{width}b}")
    while bits.bit_length() >= polynomial.bit_length():
        aligned = polynomial << (bits.bit_length() - polynomial.bit_length())
        if trace:
            print(f"  {aligned:{width}b} XOR\n  {bits ^ aligned:0{width}b}")
        bits ^= aligned
    return bits


def multiply(a, b):                       # XOR 덧셈을 쓰는 다항식 곱 (나눗셈의 역연산)
    out = 0
    while b:
        out ^= a if b & 1 else 0
        a, b = a << 1, b >> 1
    return out


degree = generator.bit_length() - 1
n = DATA_BITS + degree
shifted = DATA << degree
print(f"데이터 {DATA:0{DATA_BITS}b} 뒤에 0 을 {degree}개 붙여 {generator:b} 로 나눈다")
crc = remainder(shifted, generator, trace=True)
frame = shifted ^ crc
print(f"나머지 {crc:0{degree}b} → 전송어 {frame:0{n}b}")
codewords = {multiply(generator, q) for q in range(1 << DATA_BITS)}   # 생성 다항식의 배수 전체
assert frame in codewords and frame >> degree == DATA


def receive(bits):                        # 수신자는 나머지만 본다
    r = remainder(bits, generator)
    assert (r == 0) == (bits in codewords)
    return r, "폐기 → 송신자가 재전송" if r else "통과"


print("\n한 비트씩 뒤집기 (자리는 오른쪽부터 0)")
for index in range(n):
    r, action = receive(frame ^ (1 << index))
    print(f"  자리 {index}: {frame ^ (1 << index):0{n}b} 나머지 {r:0{degree}b} {action}")

r, action = receive(frame ^ ERROR)
print(f"\n오류 {ERROR:0{n}b} → 수신 {frame ^ ERROR:0{n}b}, 나머지 {r:0{degree}b}: {action}")
if ERROR and r == 0:
    print("  오류가 있는데도 통과했다. 오류 무늬가 생성 다항식의 배수다")

print("\n버스트 길이   전체   놓침   비율")
missed = {}
for length in range(1, n + 1):
    patterns = [e << s for e in range(1 << length) if e & 1 and e.bit_length() == length for s in range(n - length + 1)]
    missed[length] = sum(receive(frame ^ e)[0] == 0 for e in patterns)
    print(f"{length:8d} {len(patterns):9d} {missed[length]:6d}   {missed[length] / len(patterns):.3f}")

assert remainder(frame, generator) == 0
assert all(remainder(frame ^ (1 << index), generator) for index in range(n))
assert all(missed[b] == 0 for b in range(1, degree + 1))         # 차수 이하의 버스트는 모두 찾는다
print(f"PASS 원본 프레임 {frame:0{n}b}와 단일 비트 오류 {n}개, 길이 {degree} 이하 버스트를 확인했다")
