# 5주차: cmp 와 조건 점프로 도는 작은 레지스터 기계. IA-32 명령 일부만 흉내 낸다 (단순화한 모형)
import re

M = 0xFFFFFFFF
ARR = [3, -1, 4, 1, -5, 9]                # dd 배열 (부호 있는 값)
# 조건 점프가 보는 플래그 (Intel 설명서의 조건 그대로)
COND = {"je": lambda f: f["ZF"], "jne": lambda f: not f["ZF"],
        "jl": lambda f: f["SF"] != f["OF"], "jge": lambda f: f["SF"] == f["OF"],
        "jg": lambda f: not f["ZF"] and f["SF"] == f["OF"], "jle": lambda f: f["ZF"] or f["SF"] != f["OF"],
        "jb": lambda f: f["CF"], "jae": lambda f: not f["CF"],
        "ja": lambda f: not f["CF"] and not f["ZF"], "jbe": lambda f: f["CF"] or f["ZF"]}


def sub_flags(a, b):
    r = (a - b) & M
    return {"CF": int(a < b), "ZF": int(r == 0), "SF": r >> 31, "OF": ((a ^ b) & (a ^ r)) >> 31}


def run(source, trace=False):
    lines = [l.strip() for l in re.sub(r";.*", "", source).replace(":", ":\n").splitlines()]   # 주석을 떼고 레이블을 한 줄로
    lines = [l for l in lines if l]
    labels = {l[:-1]: i for i, l in enumerate(lines) if l.endswith(":")}
    reg, f, pc, steps = {"eax": 0, "ebx": 0, "ecx": 0, "edx": 0}, {"CF": 0, "ZF": 0, "SF": 0, "OF": 0}, 0, 0

    def val(x):
        if x.startswith("[arr+"):                     # [arr+레지스터*4]
            return ARR[reg[x[5:8]]] & M
        return reg[x] if x in reg else int(x, 0) & M

    while pc < len(lines):
        line, pc = lines[pc], pc + 1
        if line.endswith(":"):
            continue
        op, _, rest = line.partition(" ")
        a = [x.strip() for x in rest.split(",")]
        steps += 1
        if op == "mov":
            reg[a[0]] = val(a[1])
        elif op == "add":
            reg[a[0]] = (reg[a[0]] + val(a[1])) & M   # 이 모형은 add 의 플래그를 쓰지 않는다
        elif op == "inc":
            reg[a[0]] = (reg[a[0]] + 1) & M
        elif op == "cmp":
            f = sub_flags(val(a[0]), val(a[1]))       # 빼 보고 플래그만 남긴다
        elif op == "jmp" or COND[op](f):
            pc = labels[a[0]]
        if trace and op == "cmp":
            print(f"   {line:<22} ecx={reg['ecx']} eax={reg['eax']:#x}  CF={f['CF']} ZF={f['ZF']} SF={f['SF']} OF={f['OF']}")
    return reg, steps


SUM = """
        mov ecx, 0              ; i
        mov eax, 0              ; 합
top:    cmp ecx, 6
        jge done                ; i >= 6 이면 끝
        add eax, [arr+ecx*4]
        inc ecx
        jmp top
done:
"""
print("1) 배열 합: cmp 를 만날 때마다의 상태")
reg, steps = run(SUM, trace=True)
print(f"   합 eax = {reg['eax']}, 실행한 명령 {steps}개")
assert reg["eax"] == sum(ARR) == 11 and steps == 2 + 6 * 5 + 2

print("2) cmp eax, ebx (eax = -1, ebx = 1) 뒤에 어느 점프가 가는가")
f = sub_flags(-1 & M, 1)
taken = [name for name, cond in COND.items() if cond(f)]
print(f"   플래그 {f}\n   가는 점프: {taken}")
assert f == {"CF": 0, "ZF": 0, "SF": 1, "OF": 0}
assert taken == ["jne", "jl", "jle", "jae", "ja"]      # 부호 있는 비교로는 작고, 부호 없는 비교로는 크다

print("PASS 배열 합 11 과 명령 34개, cmp -1, 1 의 플래그와 가는 점프 다섯 가지를 확인했다")
