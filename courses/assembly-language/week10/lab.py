# 10주차: 문자열 명령 movsb·stosb·scasb 와 rep 접두사, 그리고 버퍼 넘침 (단순화한 모형)
M = 0xFFFFFFFF
mem = bytearray(64)
reg = {"eax": 0, "ecx": 0, "esi": 0, "edi": 0}
DF = 0                                    # 방향 플래그: cld 뒤 0(주소가 커짐), std 뒤 1(작아짐)
ZF = 0


def step():
    return -1 if DF else 1

def rep_movsb():                          # ecx 번: [edi] <- [esi], esi·edi 를 한 칸씩 옮긴다
    while reg["ecx"]:
        mem[reg["edi"]] = mem[reg["esi"]]
        reg["esi"] += step()
        reg["edi"] += step()
        reg["ecx"] -= 1


def rep_stosb():                          # ecx 번: [edi] <- al
    while reg["ecx"]:
        mem[reg["edi"]] = reg["eax"] & 0xFF
        reg["edi"] += step()
        reg["ecx"] -= 1


def repne_scasb():                        # al 과 [edi] 를 견주며 전진. 같은 것을 만나거나 ecx 가 0 이면 멈춘다
    global ZF
    while reg["ecx"]:
        ZF = int(mem[reg["edi"]] == reg["eax"] & 0xFF)
        reg["edi"] += step()
        reg["ecx"] = (reg["ecx"] - 1) & M
        if ZF:
            break


def strlen(addr):                         # 관용구: mov ecx,-1 / xor al,al / repne scasb / not ecx / dec ecx
    reg.update(eax=0, ecx=M, edi=addr)
    repne_scasb()
    left = reg["ecx"]
    return (~left & M) - 1, left


SRC, DST, NEIGHBOR = 0, 16, 32            # src: 문자열, dst: 16바이트 버퍼, 그 바로 뒤에 이웃 변수(dd)
mem[SRC:SRC + 6] = b"hello\0"
mem[NEIGHBOR:NEIGHBOR + 4] = (0x12345678).to_bytes(4, "little")

n, left = strlen(SRC)
print(f"1) repne scasb 로 strlen: 남은 ecx={left:#x}, 길이 {n}, edi={reg['edi']}")
assert n == 5 and left == 0xFFFFFFF9 and reg["edi"] == 6

reg.update(esi=SRC, edi=DST, ecx=n + 1)   # 널 문자까지 6바이트 복사
rep_movsb()
print(f"2) rep movsb 6바이트: dst={bytes(mem[DST:DST + 6])} esi={reg['esi']} edi={reg['edi']} ecx={reg['ecx']}")
assert bytes(mem[DST:DST + 6]) == b"hello\0" and (reg["esi"], reg["edi"], reg["ecx"]) == (6, 22, 0)

reg.update(eax=ord("l"), edi=SRC, ecx=6)  # 문자 'l' 찾기
repne_scasb()
print(f"3) 'l' 찾기: ZF={ZF}, 찾은 자리 = edi - 1 = {reg['edi'] - 1}, 남은 ecx={reg['ecx']}")
assert ZF == 1 and reg["edi"] - 1 == 2 and reg["ecx"] == 3


print("4) rep stosb 로 16바이트 버퍼 dst 를 'A' 로 채우기와 이웃 변수")
results = {}
for count in (16, 18, 20):
    mem[NEIGHBOR:NEIGHBOR + 4] = (0x12345678).to_bytes(4, "little")
    reg.update(eax=ord("A"), edi=DST, ecx=count)
    rep_stosb()
    results[count] = int.from_bytes(mem[NEIGHBOR:NEIGHBOR + 4], "little")
    print(f"   {count}바이트 -> 이웃 = {results[count]:#010x}")
assert results == {16: 0x12345678, 18: 0x12344141, 20: 0x41414141}
print("PASS scasb 로 길이 5, movsb 복사, 문자 찾기, 16바이트 버퍼를 넘긴 쓰기가 이웃을 바꾸는 것을 확인했다")
