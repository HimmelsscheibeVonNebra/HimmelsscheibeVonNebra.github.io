# 7주차: 링커의 심볼 해결. 목적 파일을 놓고, 정의된 심볼에 주소를 주고, 아카이브에서 필요한 것만 꺼낸다 (단순화한 모형)
TEXT = 0x8049000
# 목적 파일: 이름 -> (크기, 정의한 심볼 {이름: 파일 안 오프셋}, 필요한 심볼)
CRT1 = ("crt1.o", 0x20, {"_start": 0}, ["main", "__libc_start_main"])
MAIN = ("main.o", 0x30, {"main": 0}, ["printf"])
LIBC_A = [("printf.o", 0x80, {"printf": 0}, ["write"]),                  # libc.a 의 멤버(크기는 지어낸 값)
          ("write.o", 0x10, {"write": 0}, []),
          ("exit.o", 0x18, {"exit": 0}, []),
          ("strlen.o", 0x14, {"strlen": 0}, []),
          ("start_main.o", 0x40, {"__libc_start_main": 0}, ["exit"])]


def link(objects, archive=()):
    placed, symtab, undefined, addr = [], {}, [], TEXT

    def add(obj):
        nonlocal addr
        name, size, defs, needs = obj
        for sym, off in defs.items():
            if sym in symtab:
                raise ValueError(f"multiple definition of `{sym}'")
            symtab[sym] = addr + off
        placed.append((name, addr, size))
        addr += size
        undefined.extend(needs)

    for obj in objects:
        add(obj)
    changed = True
    while changed:                        # 아카이브: 아직 없는 심볼을 정의한 멤버만 꺼낸다
        changed = False
        for member in archive:
            if member[0] not in [p[0] for p in placed] and any(s in member[2] and s not in symtab for s in undefined):
                add(member)
                changed = True
    return placed, symtab, sorted({s for s in undefined if s not in symtab})


print("1) ld main.o  (libc 없이)")
placed, symtab, missing = link([MAIN])
print(f"   undefined reference: {missing}, 진입점 _start 있음: {'_start' in symtab}")
assert missing == ["printf"] and "_start" not in symtab

print("2) gcc -static -no-pie main.o  (crt1.o + main.o + libc.a)")
placed, symtab, missing = link([CRT1, MAIN], LIBC_A)
for name, addr, size in placed:
    print(f"   {addr:#x}  {size:#5x}  {name}")
for sym in sorted(symtab, key=symtab.get):
    print(f"   {symtab[sym]:08x} T {sym}")
assert missing == [] and [p[0] for p in placed] == ["crt1.o", "main.o", "printf.o", "write.o", "start_main.o", "exit.o"]
assert symtab["main"] == 0x8049020 and symtab["printf"] == 0x8049050 and "strlen" not in symtab

print("3) 같은 이름을 두 파일이 정의하면")
try:
    link([MAIN, ("other.o", 8, {"main": 0}, [])])
    raise AssertionError("오류가 나야 한다")
except ValueError as e:
    print("   ld:", e)

print("4) 시작 흐름: _start -> __libc_start_main(main, argc, argv) -> main -> exit")
trace = []
def exit_(code): trace.append(f"exit({code})"); return code
def main(argc, argv): trace.append(f"main(argc={argc})"); return 7
def libc_start_main(main_fn, argc, argv): trace.append("__libc_start_main"); return exit_(main_fn(argc, argv))
def start(stack): trace.append("_start"); return libc_start_main(main, stack[0], stack[1:])
status = start([1, "./prog"])
print("   " + " -> ".join(trace) + f", 종료 코드 {status}")
assert status == 7 and trace[-1] == "exit(7)"
print("PASS 없는 심볼 찾기, 아카이브에서 필요한 멤버 4개만 꺼내기, 중복 정의, 시작 흐름을 확인했다")
