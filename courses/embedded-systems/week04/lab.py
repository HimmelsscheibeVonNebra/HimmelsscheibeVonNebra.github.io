# 4주차: 레지스터 비트 조작 — 세트, 클리어, 토글, 필드 수정 (교육용 MCU 의 가상 GPIO 레지스터)
MASK32 = 0xFFFFFFFF
OUT_INIT = 0x90            # OUT 레지스터의 처음 값: 핀 7 과 핀 4 가 1
LED_PIN = 5
MODE_INPUT, MODE_OUTPUT, MODE_ALT, MODE_ANALOG = 0, 1, 2, 3     # MODE 는 핀마다 2비트


def set_bit(reg, n):
    return (reg | (1 << n)) & MASK32               # reg |= (1u << n);


def clear_bit(reg, n):
    return reg & ~(1 << n) & MASK32                # reg &= ~(1u << n);


def toggle_bit(reg, n):
    return (reg ^ (1 << n)) & MASK32               # reg ^= (1u << n);


def write_field(reg, pos, width, value):
    mask = ((1 << width) - 1) << pos               # 먼저 필드를 지우고, 그다음 새 값을 OR 한다
    return ((reg & ~mask) | ((value << pos) & mask)) & MASK32


def read_field(reg, pos, width):
    return (reg >> pos) & ((1 << width) - 1)


def show(label, value, bits=8):
    print(f"{label:<28} 0x{value:0{bits // 4}X}  {value:0{bits}b}")


out = OUT_INIT
show("OUT 처음 값", out)
s = set_bit(out, LED_PIN);    show(f"OUT |=  (1 << {LED_PIN})", s)
c = clear_bit(s, 7);          show("OUT &= ~(1 << 7)", c)
t = toggle_bit(c, 4);         show("OUT ^=  (1 << 4)", t)
wrong = (1 << LED_PIN) & MASK32
show(f"잘못: OUT = (1 << {LED_PIN})", wrong)
print("  → 대입은 핀 7 과 핀 4 를 함께 지운다.  읽고-고치고-쓰기를 해야 한다")

mode = 0
m1 = write_field(mode, 2 * LED_PIN, 2, MODE_OUTPUT);   show("MODE 핀 5 = 출력(01)", m1, 16)
m2 = write_field(m1, 2 * LED_PIN, 2, MODE_ANALOG);     show("MODE 핀 5 = 아날로그(11)", m2, 16)
m3 = write_field(m2, 2 * LED_PIN, 2, MODE_ALT);        show("MODE 핀 5 = 대체 기능(10)", m3, 16)
or_only = m2 | (MODE_ALT << (2 * LED_PIN));            show("잘못: 지우지 않고 OR 만", or_only, 16)
print("핀 5 의 MODE 필드 읽기:", read_field(m3, 2 * LED_PIN, 2), "/ OR 만 했을 때:", read_field(or_only, 2 * LED_PIN, 2))

assert (s, c, t, wrong) == (0xB0, 0x30, 0x20, 0x20)
assert (m1, m2, m3, or_only) == (0x400, 0xC00, 0x800, 0xC00)
assert read_field(m3, 10, 2) == MODE_ALT and read_field(or_only, 10, 2) == MODE_ANALOG
assert clear_bit(0xFFFFFFFF, 31) == 0x7FFFFFFF
print("PASS OUT 0x90 → 0xB0 → 0x30 → 0x20, MODE 필드는 지우고 써야 0x800 이 된다")
