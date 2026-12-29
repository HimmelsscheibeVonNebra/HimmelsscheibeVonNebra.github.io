# 13주차: 디버거의 중단점(0xcc 패치)과 스택 카나리아 검사 (단순화한 모형)
REG = ["eax", "ecx", "edx", "ebx", "esp", "ebp", "esi", "edi"]
ORG = 0x8049000
code = bytearray.fromhex("b805000000 40 40 bb07000000 c3")   # mov eax,5 / inc eax / inc eax / mov ebx,7 / ret
cpu = {"eax": 0, "ebx": 0, "eip": ORG}


def run():
    """ret 나 int3 를 만날 때까지 실행한다. 멈춘 까닭을 돌려준다."""
    while True:
        b = code[cpu["eip"] - ORG]
        if b == 0xCC:                     # int3: 1바이트. 함정이 걸릴 때 eip 는 이미 다음 바이트를 가리킨다
            cpu["eip"] += 1
            return "SIGTRAP"
        if b == 0xC3:
            return "ret"
        if 0xB8 <= b <= 0xBF:             # mov r32, imm32
            at = cpu["eip"] - ORG
            cpu[REG[b - 0xB8]] = int.from_bytes(code[at + 1:at + 5], "little")
            cpu["eip"] += 5
        elif 0x40 <= b <= 0x47:           # inc r32
            cpu[REG[b - 0x40]] += 1
            cpu["eip"] += 1
        else:
            raise ValueError(f"SIGILL: 모르는 바이트 {b:02x} (명령의 중간에서 시작했는가?)")


saved = {}
def set_break(addr):                      # 디버거: 원래 바이트를 적어 두고 0xcc 를 쓴다
    saved[addr] = code[addr - ORG]
    code[addr - ORG] = 0xCC


def remove_break(addr):                   # 원래 바이트를 되돌리고 eip 를 그 명령의 처음으로 돌린다
    code[addr - ORG] = saved.pop(addr)
    cpu["eip"] = addr


print("1) break *0x8049006 (둘째 inc)")
print("   패치 전:", code.hex(" "))
set_break(0x8049006)
print("   패치 후:", code.hex(" "))
why = run()
print(f"   {why}: eip={cpu['eip']:#x} eax={cpu['eax']} ebx={cpu['ebx']}")
assert (why, cpu["eip"], cpu["eax"], cpu["ebx"]) == ("SIGTRAP", 0x8049007, 6, 0)
remove_break(0x8049006)
why = run()
print(f"   delete 뒤 continue -> {why}: eip={cpu['eip']:#x} eax={cpu['eax']} ebx={cpu['ebx']}")
assert (why, cpu["eax"], cpu["ebx"]) == ("ret", 7, 7) and 0xCC not in code

print("2) 명령의 중간(0x8049001)에 중단점을 걸면")
cpu.update(eax=0, ebx=0, eip=ORG)
set_break(0x8049001)                      # mov eax, 5 의 즉치값 첫 바이트가 0xcc 로 바뀐다
why = run()
print(f"   멈추지 않고 {why}, eax={cpu['eax']:#x} (즉치값 05 가 cc 로 바뀌어 0xcc + 2)")
assert why == "ret" and cpu["eax"] == 0xCE
remove_break(0x8049001)

print("3) 스택 카나리아: [buf 16바이트][카나리아][보관한 ebp][반환 주소]")
CANARY = 0x5A3C0F00
def call_with_input(n):
    frame = bytearray(16) + CANARY.to_bytes(4, "little") + (0xBFFFF0C8).to_bytes(4, "little") \
        + (0x8049123).to_bytes(4, "little")
    frame[0:n] = b"A" * n                 # 길이를 검사하지 않는 복사
    canary_ok = int.from_bytes(frame[16:20], "little") == CANARY
    return canary_ok, int.from_bytes(frame[24:28], "little")

for n in (16, 17, 28):
    ok, ret = call_with_input(n)
    print(f"   {n}바이트 복사: 카나리아 {'그대로' if ok else '바뀜 -> __stack_chk_fail'}, 반환 주소 칸 {ret:#x}")
assert call_with_input(16) == (True, 0x8049123) and call_with_input(17)[0] is False
assert call_with_input(28) == (False, 0x41414141)
print("PASS 0xcc 패치와 복원, eip 되돌리기, 명령 중간 중단점의 부작용, 카나리아가 넘침을 잡는 것을 확인했다")
