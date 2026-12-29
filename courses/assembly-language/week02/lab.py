# 2주차: 레지스터와 부분 레지스터(eax/ax/ah/al), mov·movzx·movsx·xchg·lea 의 모형 (단순화한 모형)
M32 = 0xFFFFFFFF
reg = {"eax": 0, "ebx": 0, "ecx": 0, "edx": 0}
# 부분 이름 -> (32비트 레지스터, 시작 비트, 폭)
PART = {}
for x in "abcd":
    PART[f"e{x}x"] = (f"e{x}x", 0, 32)
    PART[f"{x}x"] = (f"e{x}x", 0, 16)
    PART[f"{x}l"] = (f"e{x}x", 0, 8)
    PART[f"{x}h"] = (f"e{x}x", 8, 8)


def get(name):
    full, shift, width = PART[name]
    return reg[full] >> shift & ((1 << width) - 1)


def put(name, value):
    """이름이 가리키는 비트만 바꾼다. 나머지 비트는 그대로 남는다."""
    full, shift, width = PART[name]
    mask = ((1 << width) - 1) << shift
    reg[full] = (reg[full] & ~mask | (value << shift) & mask) & M32


def width(name):
    return PART[name][2]


def step(text):
    op, rest = text.split(" ", 1)
    dst, src = [a.strip() for a in rest.split(",", 1)]
    if op == "mov":
        put(dst, get(src) if src in PART else int(src, 0))
    elif op == "movzx":                   # 윗부분을 0 으로 채운다
        put(dst, get(src))
    elif op == "movsx":                   # 윗부분을 부호 비트로 채운다
        v, w = get(src), width(src)
        put(dst, v - (1 << w) if v >> (w - 1) else v)
    elif op == "xchg":
        a, b = get(dst), get(src)
        put(dst, b)
        put(src, a)
    elif op == "lea":                     # lea r, [base+index*scale] : 주소 계산만 하고 메모리는 읽지 않는다
        base, rest2 = src.strip("[]").split("+")
        index, scale = rest2.split("*")
        put(dst, get(base) + get(index) * int(scale))
    print(f"{text:<24} eax={reg['eax']:08x} ebx={reg['ebx']:08x} ecx={reg['ecx']:08x} edx={reg['edx']:08x}")


PROGRAM = ["mov eax, 0x11223344", "mov ax, 0xeeff", "mov al, 0x01", "mov ah, 0x02",
           "mov ebx, eax", "mov cl, 0x80", "movzx edx, cl", "movsx edx, cl",
           "xchg eax, ecx", "mov eax, 7", "lea eax, [eax+eax*4]"]
seen = []
for line in PROGRAM:
    step(line)
    seen.append(dict(reg))
assert seen[1]["eax"] == 0x1122EEFF       # 16비트 쓰기는 윗 16비트를 지우지 않는다
assert seen[3]["eax"] == 0x11220201       # al, ah 는 각자 8비트만 바꾼다
assert seen[6]["edx"] == 0x00000080 and seen[7]["edx"] == 0xFFFFFF80
assert seen[8]["eax"] == 0x00000080 and seen[8]["ecx"] == 0x11220201
assert reg["eax"] == 35                   # eax + eax*4 = 5 * eax
print("PASS 부분 레지스터 쓰기, 0 확장과 부호 확장, xchg, lea 의 결과를 확인했다")
