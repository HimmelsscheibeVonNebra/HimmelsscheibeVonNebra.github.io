# 1주차 실습: 진법 변환과 UTF-8 바이트를 손 계산 규칙 그대로 구현해 검산한다.
NUMBERS = [19, 45, 182]      # 바꿔 볼 값
TEXT = "A가!"                # 바꿔 볼 문자열
DIGITS = "0123456789ABCDEF"

def to_base(n, base):
    """n을 base로 나눈 나머지를 역순으로 모은다. (자릿수 문자열, 나눗셈 기록)"""
    steps, digits = [], ""
    while n > 0:
        q, r = divmod(n, base)
        steps.append((n, q, r))
        digits = DIGITS[r] + digits
        n = q
    return digits or "0", steps

def from_base(text, base):
    """왼쪽 자리부터 '지금까지의 값 × base + 이번 자리'를 반복한다."""
    value = 0
    for ch in text:
        value = value * base + DIGITS.index(ch)
    return value

def utf8_encode(cp):
    """코드 포인트 하나를 UTF-8 바이트 목록으로 바꾼다."""
    if cp < 0x80:
        return [cp]
    if cp < 0x800:
        return [0xC0 | cp >> 6, 0x80 | cp & 0x3F]
    if cp < 0x10000:
        return [0xE0 | cp >> 12, 0x80 | (cp >> 6) & 0x3F, 0x80 | cp & 0x3F]
    return [0xF0 | cp >> 18, 0x80 | (cp >> 12) & 0x3F, 0x80 | (cp >> 6) & 0x3F, 0x80 | cp & 0x3F]

print("[1] 45를 2로 나누기")
bits, steps = to_base(45, 2)
for n, q, r in steps:
    print(f"  {n:>3} ÷ 2 = {q:>2} … 나머지 {r}")
print("  나머지를 역순으로:", bits)

print("[2] 진법 변환표")
print("  10진   2진        16진")
for n in NUMBERS:
    b, h = to_base(n, 2)[0], to_base(n, 16)[0]
    assert from_base(b, 2) == n and from_base(h, 16) == n
    assert b == format(n, "b") and h == format(n, "X")
    print(f"  {n:>4}   {b:<9} {h}")

print("[3] 문자 → 코드 포인트 → UTF-8 바이트")
total = []
for ch in TEXT:
    encoded = utf8_encode(ord(ch))
    assert bytes(encoded) == ch.encode("utf-8")
    total += encoded
    print(f"  {ch!r}  U+{ord(ch):04X}  {' '.join(f'{b:02X}' for b in encoded)}  ({len(encoded)}바이트)")
print(f"  문자 {len(TEXT)}개, 바이트 {len(total)}개: {' '.join(f'{b:02X}' for b in total)}")

assert to_base(45, 2)[0] == "101101" and to_base(182, 16)[0] == "B6"
assert utf8_encode(0xAC00) == [0xEA, 0xB0, 0x80] and utf8_encode(233) == [0xC3, 0xA9]
assert bytes(total).decode("utf-8") == TEXT
print("PASS 진법 변환 3개와 UTF-8 인코딩이 손 계산 규칙과 일치")
