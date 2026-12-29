# 8주차: GCC 인라인 어셈블리의 제약 글자, clobber 목록, cmpxchg·xadd·rdtsc·cpuid 의 의미 (단순화한 모형)
M = 0xFFFFFFFF
LETTER = {"a": "eax", "b": "ebx", "c": "ecx", "d": "edx", "S": "esi", "D": "edi"}   # i386 레지스터 제약


def place(inputs):
    """입력 제약 [("a", 값), ...] 을 보고 컴파일러가 asm 직전에 채울 레지스터를 정한다."""
    return {LETTER[letter]: value for letter, value in inputs}


print("1) asm volatile(\"int $0x80\" : \"=a\"(ret) : \"a\"(4), \"b\"(fd), \"c\"(buf), \"d\"(len) : \"memory\")")
regs = place([("a", 4), ("b", 1), ("c", 0x804A000), ("d", 16)])
print("   int $0x80 직전:", {k: hex(v) for k, v in regs.items()})
assert regs == {"eax": 4, "ebx": 1, "ecx": 0x804A000, "edx": 16}


def run_with_clobbers(clobbers, x=41):
    """본문이 실제로는 ecx 를 망가뜨리는 asm. 컴파일러는 clobber 목록에 없는 레지스터에 x 를 둘 수 있다."""
    home = [r for r in ("ecx", "edx", "ebx") if r not in clobbers][0]
    regs = {home: x}
    regs["ecx"] = 0xDEAD                  # asm 본문이 한 일
    return home, regs[home] + 1           # return x + 1


print("2) clobber 목록")
for clobbers in ([], ["ecx"]):
    home, result = run_with_clobbers(clobbers)
    print(f"   clobber={clobbers!s:<8} x 를 둔 곳 {home}, x + 1 = {result:#x}")
assert run_with_clobbers([])[1] == 0xDEAE and run_with_clobbers(["ecx"])[1] == 42


def cmpxchg(mem, eax, src):               # lock cmpxchg [mem], src
    if mem[0] == eax:
        mem[0] = src
        return eax, 1                     # 같으면 src 를 저장, ZF = 1
    return mem[0], 0                      # 다르면 eax 에 지금 값을 읽어 온다, ZF = 0


def xadd(mem, src):                       # lock xadd [mem], src : 더하고, 더하기 전 값을 src 로 돌려준다
    old, mem[0] = mem[0], (mem[0] + src) & M
    return old


print("3) cmpxchg 로 1 더하기: 중간에 다른 흐름이 값을 바꾸면 다시 한다")
counter, tries, old = [10], 0, 10         # old = 처음 읽은 값
interfere = True
while True:
    tries += 1
    if interfere:                         # 읽은 뒤, cmpxchg 전에 다른 흐름이 10 -> 15 로 바꾼다
        counter[0], interfere = 15, False
    old, zf = cmpxchg(counter, old, old + 1)
    print(f"   시도 {tries}: ZF={zf} counter={counter[0]} eax={old}")
    if zf:
        break
assert tries == 2 and counter[0] == 16
assert xadd(counter, 4) == 16 and counter[0] == 20

print("4) 두 레지스터에 나뉘어 나오는 결과")
edx, eax = 0x12, 0x9ABCDEF0               # rdtsc: 64비트 값의 윗부분이 edx, 아랫부분이 eax
tsc = edx << 32 | eax
ebx, edx2, ecx = 0x756E6547, 0x49656E69, 0x6C65746E   # cpuid(eax=0): 제조사 문자열이 ebx, edx, ecx 순서
vendor = b"".join(r.to_bytes(4, "little") for r in (ebx, edx2, ecx)).decode()
print(f"   rdtsc -> {tsc:#x}   cpuid(0) -> {vendor!r}")
assert tsc == 0x129ABCDEF0 and vendor == "GenuineIntel"
print("PASS 제약 글자의 레지스터 배치, clobber 누락의 결과, cmpxchg 재시도 2회, rdtsc·cpuid 조립을 확인했다")
