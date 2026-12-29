# 3주차: 바이트 단위 메모리, 리틀 엔디언, 유효 주소 계산 [base + index*scale + disp] (단순화한 모형)
BASE = 0x804A000                          # 모형의 .data 시작 주소
mem = bytearray(64)
SIZE = {"byte": 1, "word": 2, "dword": 4}


def store(addr, value, size):
    mem[addr - BASE:addr - BASE + SIZE[size]] = (value & (256 ** SIZE[size] - 1)).to_bytes(SIZE[size], "little")


def load(addr, size):
    return int.from_bytes(mem[addr - BASE:addr - BASE + SIZE[size]], "little")


def dump(addr, n):
    return mem[addr - BASE:addr - BASE + n].hex(" ")


def ea(base=0, index=0, scale=1, disp=0):
    """유효 주소: 기저 + 첨자*배율 + 변위. 배율은 1, 2, 4, 8 뿐이다."""
    assert scale in (1, 2, 4, 8)
    return (base + index * scale + disp) & 0xFFFFFFFF


# .data 배치:  var: dd 0x11223344   buf: dd 0xffffffff   ptr: dd var   arr: dd 10, 20, 30, 40
var, buf, ptr, arr = BASE, BASE + 4, BASE + 8, BASE + 16
store(var, 0x11223344, "dword")
store(buf, 0xFFFFFFFF, "dword")
store(ptr, var, "dword")
for i, v in enumerate([10, 20, 30, 40]):
    store(arr + 4 * i, v, "dword")

print("1) 리틀 엔디언")
print(f"   var 의 4바이트: {dump(var, 4)}   word [var+1] = {load(var + 1, 'word'):#06x}")
assert dump(var, 4) == "44 33 22 11" and load(var + 1, "word") == 0x2233

print("2) 크기 지정: buf 는 처음에 ff ff ff ff")
store(buf, 1, "byte")
after_byte = load(buf, "dword")
store(buf, 1, "dword")
print(f"   mov byte [buf], 1 뒤 {after_byte:#010x}   mov dword [buf], 1 뒤 {load(buf, 'dword'):#010x}")
assert after_byte == 0xFFFFFF01 and load(buf, "dword") == 1

print("3) 유효 주소")
rows = [("[arr]", ea(disp=arr)), ("[eax]            eax=arr", ea(base=arr)),
        ("[eax+4]          eax=arr", ea(base=arr, disp=4)),
        ("[arr+ebx*4]      ebx=2", ea(index=2, scale=4, disp=arr)),
        ("[eax+ebx*4+4]    eax=arr, ebx=2", ea(base=arr, index=2, scale=4, disp=4))]
for text, addr in rows:
    print(f"   {text:<34} -> {addr:#x} : {load(addr, 'dword')}")
assert [load(a, "dword") for _, a in rows] == [10, 10, 20, 30, 40]
assert rows[3][1] == 0x804A018

print("4) 포인터")
p = load(ptr, "dword")                    # mov eax, [ptr]  : ptr 에 든 값(= var 의 주소)
print(f"   mov eax, ptr -> {ptr:#x}   mov eax, [ptr] -> {p:#x}   mov eax, [eax] -> {load(p, 'dword'):#x}")
assert p == var and load(p, "dword") == 0x11223344
print("PASS 리틀 엔디언, 크기 지정, 유효 주소 다섯 가지, 포인터 역참조를 확인했다")
