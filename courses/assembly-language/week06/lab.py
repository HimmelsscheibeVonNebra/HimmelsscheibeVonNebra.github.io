# 6주차: push/pop/call/ret 과 cdecl 스택 프레임을 한 단어씩 따라가는 추적기 (단순화한 모형)
mem = {}                                  # 주소 -> 32비트 값 (스택만 흉내 낸다)
reg = {"eax": 0, "ebp": 0, "esp": 0xBFFFF000}   # 실제 스택 주소는 실행마다 다르다
log = []


def push(v):
    reg["esp"] -= 4                       # 먼저 esp 를 4 내리고
    mem[reg["esp"]] = v                   # 그 자리에 쓴다


def pop():
    reg["esp"] += 4
    return mem[reg["esp"] - 4]


def call(func, return_address):
    push(return_address)                  # call = 다음 명령의 주소를 push 하고 점프
    func()
    assert pop() == return_address        # ret = pop 해서 그 주소로 점프


def show(title):
    print(f"   {title}: esp={reg['esp']:#x} ebp={reg['ebp']:#x}")
    for addr in sorted(a for a in mem if a >= reg["esp"]):
        print(f"      [{addr:#x}] = {mem[addr]:#x}")


def sum3():                               # int sum3(int a, int b, int c)
    push(reg["ebp"])                      # push ebp
    reg["ebp"] = ebp = reg["esp"]         # mov ebp, esp
    reg["esp"] -= 4                       # sub esp, 4      지역 변수 [ebp-4]
    mem[ebp - 4] = mem[ebp + 8] + mem[ebp + 12]          # 지역 = a + b
    show("sum3 안")
    reg["eax"] = mem[ebp - 4] + mem[ebp + 16]            # 반환값 = 지역 + c
    reg["esp"] = reg["ebp"]               # leave = mov esp, ebp
    reg["ebp"] = pop()                    #         pop ebp


def fact():                               # int fact(int n): 재귀
    push(reg["ebp"])
    reg["ebp"] = ebp = reg["esp"]
    n = mem[ebp + 8]
    log.append((n, reg["esp"]))
    if n <= 1:
        reg["eax"] = 1
    else:
        push(n - 1)
        call(fact, 0x8049060)
        reg["esp"] += 4                   # 호출자가 인자를 치운다
        reg["eax"] *= mem[ebp + 8]
    reg["ebp"] = pop()


start = reg["esp"]
print("1) sum3(10, 20, 30): 인자는 오른쪽부터 push")
for arg in (30, 20, 10):
    push(arg)
call(sum3, 0x8049010)
reg["esp"] += 12                          # add esp, 12
print(f"   돌아온 뒤 eax={reg['eax']} esp={reg['esp']:#x}")
assert reg["eax"] == 60 and reg["esp"] == start
assert mem[start - 16] == 0x8049010 and mem[start - 12] == 10     # 진입 때 [esp] = 반환 주소, [esp+4] = a

print("2) fact(5): 깊이마다의 esp")
push(5)
call(fact, 0x8049030)
reg["esp"] += 4
for n, esp in log:
    print(f"   n={n} esp={esp:#x}")
gaps = {a[1] - b[1] for a, b in zip(log, log[1:])}
print(f"   fact(5)={reg['eax']}, 한 단계에 스택 {gaps} 바이트")
assert reg["eax"] == 120 and gaps == {12} and reg["esp"] == start
print("PASS sum3 의 프레임과 반환값 60, fact(5)=120 과 단계마다 12바이트씩 내려가는 스택을 확인했다")
