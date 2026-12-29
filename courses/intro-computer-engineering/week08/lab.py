# 8주차 실습: 1~7주 모의문제 자기 점검. MY_ANSWERS 에 자기 답을 적고 실행하면 채점한다.
import struct

MY_ANSWERS = {          # 직접 푼 답으로 바꿔 본다 (기본값은 모범 답)
    "Q1": "101101", "Q2": 4, "Q3": -13, "Q4": -116, "Q5": (1, 1),
    "Q6": 12, "Q7": 2, "Q8": 3.5, "Q9": 3, "Q10": (2, 0x345), "Q11": "rwxr-x---",
}

q5_full_adder = lambda a, b, cin: (a ^ b ^ cin, (a & b) | (cin & (a ^ b)))

def q6_cpu(program, mem_init):
    """4주차 가상 CPU의 직선 명령만(LDI 40, ADD 30, STA 20, HLT FF)."""
    mem = dict(mem_init)
    code, pc, acc = bytes.fromhex(program), 0, 0
    while code[pc] != 0xFF:
        op, arg = code[pc], code[pc + 1]
        pc += 2
        acc = arg if op == 0x40 else (acc + mem[arg]) & 255 if op == 0x30 else acc
        if op == 0x20:
            mem[arg] = acc
    return mem

def q7_cache(addresses, block=16, lines=2):
    cache, hits = [None] * lines, 0
    for a in addresses:
        number = a // block
        hits += cache[number % lines] == number
        cache[number % lines] = number
    return hits

def q9_binary(items, target):
    low, high, count = 0, len(items) - 1, 0
    while low <= high:
        mid = (low + high) // 2
        count += 1
        if items[mid] == target:
            break
        low, high = (mid + 1, high) if items[mid] < target else (low, mid - 1)
    return count

def q11_mode(octal):
    return "".join("rwx"[i] if int(d) >> (2 - i) & 1 else "-" for d in octal for i in range(3))

KEY = {
    "Q1": ("45의 2진수", format(45, "b")),
    "Q2": ("'A가'의 UTF-8 바이트 수", len("A가".encode("utf-8"))),
    "Q3": ("0xF3을 8비트 2의 보수로 읽은 값", struct.unpack("b", bytes([0xF3]))[0]),
    "Q4": ("8비트 부호 있는 120+20", struct.unpack("b", bytes([(120 + 20) & 255]))[0]),
    "Q5": ("전가산기 1+1+올림 1의 (S, Cout)", q5_full_adder(1, 1, 1)),
    "Q6": ("LDI 07, ADD 80, STA 81 뒤 M[81] (M[80]=5)", q6_cpu("40 07 30 80 20 81 FF 00", {0x80: 5})[0x81]),
    "Q7": ("줄 2개·블록 16 캐시, 주소 0,4,8,32,0 의 적중 수", q7_cache([0, 4, 8, 32, 0])),
    "Q8": ("적중률 95%, 확인 1, 추가 50일 때 평균 비용", 1 + 0.05 * 50),
    "Q9": ("[2,5,8,12,16,23,38]에서 16의 이진 탐색 방문 수", q9_binary([2, 5, 8, 12, 16, 23, 38], 16)),
    "Q10": ("주소 0x2345, 페이지 4096바이트의 (페이지, 오프셋)", divmod(0x2345, 4096)),
    "Q11": ("권한 750의 기호 표기", q11_mode("750")),
}

print("문항  판정  정답           내용")
score = 0
for name, (text, answer) in KEY.items():
    ok = MY_ANSWERS.get(name) == answer
    score += ok
    shown = f"(2, 0x{answer[1]:03X})" if name == "Q10" else str(answer)
    print(f"{name:<4}  {'O' if ok else 'X'}     {shown:<13}  {text}")
print(f"점수 {score}/{len(KEY)}")

assert KEY["Q1"][1] == "101101" and KEY["Q3"][1] == -13 and KEY["Q4"][1] == -116
assert KEY["Q6"][1] == 12 and KEY["Q7"][1] == 2 and KEY["Q9"][1] == 3
assert KEY["Q10"][1] == (2, 0x345) and KEY["Q11"][1] == "rwxr-x---"
assert bytes([0xF3]).decode("latin-1") == "ó" and 0xF3 == 243
print(f"PASS 모의문제 {len(KEY)}문항의 정답을 계산으로 확인 (내 점수 {score}점)")
