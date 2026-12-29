# 11주차: i386 C 구조체의 오프셋·여백·크기, 배열 요소의 주소, 연결 리스트 걷기 (단순화한 모형)
SIZE = {"char": 1, "short": 2, "int": 4, "ptr": 4}     # i386: 이 네 가지는 크기 = 정렬 단위


def align_up(x, a):
    return (x + a - 1) // a * a


def layout(fields):
    """[(이름, 타입)] -> ({이름: 오프셋}, 전체 크기, 정렬 단위). C 컴파일러의 규칙."""
    offsets, pos, biggest = {}, 0, 1
    for name, typ in fields:
        pos = align_up(pos, SIZE[typ])                 # 필드는 자기 크기의 배수 오프셋에
        offsets[name] = pos
        pos += SIZE[typ]
        biggest = max(biggest, SIZE[typ])
    return offsets, align_up(pos, biggest), biggest    # 전체 크기는 가장 큰 정렬 단위의 배수로


STRUCTS = {"loose": [("a", "char"), ("b", "int"), ("c", "short")],
           "tight": [("b", "int"), ("c", "short"), ("a", "char")],
           "exact": [("a", "char"), ("b", "char"), ("c", "short"), ("d", "int")],
           "node": [("value", "int"), ("next", "ptr")]}
print("1) 구조체 배치")
sizes = {}
for name, fields in STRUCTS.items():
    offsets, size, _ = layout(fields)
    sizes[name] = size
    packed = sum(SIZE[t] for _, t in fields)
    print(f"   {name:<6} 오프셋 {offsets}  크기 {size}  (여백 {size - packed}바이트)")
assert layout(STRUCTS["loose"])[0] == {"a": 0, "b": 4, "c": 8}
assert sizes == {"loose": 12, "tight": 8, "exact": 8, "node": 8}

print("2) 배열 요소의 주소")
BASE = 0x804A000
int_elem = BASE + 5 * 4                               # int a[10] 의 a[5] : [base + 5*4]
grid = BASE + 2 * 16 + 3 * 4                          # int g[3][4] 의 g[2][3] : 한 행이 16바이트
off, size, _ = layout(STRUCTS["loose"])
field = BASE + 3 * size + off["c"]                    # struct loose v[4] 의 v[3].c
print(f"   a[5] {int_elem:#x}   g[2][3] {grid:#x}   v[3].c {field:#x}")
assert (int_elem, grid, field) == (0x804A014, 0x804A02C, 0x804A02C)

print("3) 연결 리스트: 노드는 { int value; node *next; } = 8바이트")
mem = bytearray(40)                                    # 주소 BASE 부터
NODES = [(0, 7, 24), (24, 5, 8), (8, 30, 0)]           # (놓인 오프셋, 값, 다음 노드의 오프셋; 0 = 끝)
for at, value, nxt in NODES:
    mem[at:at + 4] = value.to_bytes(4, "little")
    mem[at + 4:at + 8] = (BASE + nxt if nxt else 0).to_bytes(4, "little")


def dword(addr):
    return int.from_bytes(mem[addr - BASE:addr - BASE + 4], "little")


p, total, path = BASE, 0, []
while p:                                               # mov eax,[ebx] / mov ebx,[ebx+4] / test ebx,ebx
    path.append(hex(p))
    total += dword(p + 0)                              # [ebx + node.value]
    p = dword(p + 4)                                   # [ebx + node.next]
print(f"   지나간 주소 {path}, 합 {total}")
assert path == ["0x804a000", "0x804a018", "0x804a008"] and total == 42
print("PASS loose 12·tight 8·exact 8 바이트, 배열 요소 주소 세 가지, 리스트 합 42 를 확인했다")
