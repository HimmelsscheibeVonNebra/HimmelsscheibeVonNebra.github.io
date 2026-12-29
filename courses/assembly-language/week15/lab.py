# 15주차: 시그널 프레임(레지스터 통째 저장·복원)과 setjmp/longjmp 의 여섯 단어 (단순화한 모형)
cpu = {"eax": 100, "ebx": 0, "ecx": 3, "edx": 0, "esi": 5, "edi": 6, "ebp": 0xBFFFF0C8,
       "esp": 0xBFFFF0A0, "eip": 0x8049010}
stack = {}                                # 주소 -> 값(단어 또는 저장한 레지스터 묶음)

print("1) div ebx (ebx = 0) 에서 SIGFPE: 커널이 프레임을 쌓고 처리기를 부른다")
FAULT_EIP = cpu["eip"]                    # 0x8049010: f7 f3 = div ebx (2바이트)
frame_at = cpu["esp"] - 0x100             # 모형의 프레임 자리(실제 크기는 다르다)
stack[frame_at] = dict(cpu)               # sigcontext: 끊긴 순간의 모든 레지스터
print(f"   저장: eip={stack[frame_at]['eip']:#x} esp={stack[frame_at]['esp']:#x} eax={stack[frame_at]['eax']}")


def handler(sig, context, fix):
    cpu.update(eax=0xAAAA, ecx=0xBBBB, edx=0xCCCC)     # 처리기는 레지스터를 마음대로 쓴다
    if fix:                                            # 저장된 문맥을 고친다: div 를 건너뛰고 eax = -1
        context["eip"] += 2
        context["eax"] = -1


def sigreturn(frame):
    cpu.update(stack.pop(frame))          # 프레임에 저장된 값으로 모든 레지스터를 되돌린다


cpu.update(esp=frame_at, eip=0x8049100)   # 처리기의 주소로
handler(8, stack[frame_at], fix=False)
sigreturn(frame_at)
print(f"   고치지 않고 돌아오면 eip={cpu['eip']:#x} eax={cpu['eax']} ecx={cpu['ecx']} -> 같은 div 를 다시 실행한다")
assert cpu["eip"] == FAULT_EIP and (cpu["eax"], cpu["ecx"], cpu["esp"]) == (100, 3, 0xBFFFF0A0)

stack[frame_at] = dict(cpu)
cpu.update(esp=frame_at, eip=0x8049100)
handler(8, stack[frame_at], fix=True)
sigreturn(frame_at)
print(f"   문맥의 eip 를 2 올리면  eip={cpu['eip']:#x} eax={cpu['eax']} ecx={cpu['ecx']} -> div 다음 명령부터")
assert cpu["eip"] == FAULT_EIP + 2 and cpu["eax"] == -1 and cpu["ecx"] == 3

print("2) setjmp / longjmp: jmp_buf = ebx, esi, edi, ebp, esp, eip")
ORDER = ["ebx", "esi", "edi", "ebp", "esp", "eip"]


def setjmp(env, return_address):
    stack[cpu["esp"] - 4] = return_address             # call setjmp 가 push 한 반환 주소
    cpu["esp"] -= 4
    env[:] = [cpu[r] for r in ORDER[:4]] + [cpu["esp"] + 4, stack[cpu["esp"]]]
    cpu["esp"] += 4                                    # ret
    cpu.update(eax=0, eip=return_address)


def longjmp(env, val):
    cpu.update(zip(ORDER, env))                        # 여섯 레지스터를 되돌리고 저장된 eip 로 점프
    cpu["eax"] = val if val else 1                     # 0 을 주면 1 로 바꾼다


env = []
cpu.update(ebx=0x1234, eip=0x8049030)
setjmp(env, 0x8049035)
print("   jmp_buf:", [hex(v) for v in env], "처음 반환값 eax =", cpu["eax"])
assert env == [0x1234, 5, 6, 0xBFFFF0C8, 0xBFFFF0A0, 0x8049035] and cpu["eax"] == 0

cpu.update(ebx=0, esi=0, edi=0, ebp=0xBFFFEF00, esp=0xBFFFEEC0, eip=0x8049200, ecx=77)   # 깊은 함수 안
longjmp(env, 0)
print(f"   longjmp(env, 0) 뒤 eip={cpu['eip']:#x} esp={cpu['esp']:#x} ebx={cpu['ebx']:#x} eax={cpu['eax']} ecx={cpu['ecx']}")
assert (cpu["eip"], cpu["esp"], cpu["ebx"], cpu["eax"]) == (0x8049035, 0xBFFFF0A0, 0x1234, 1)
assert cpu["ecx"] == 77                                # jmp_buf 에 없는 레지스터는 되돌아가지 않는다
print("PASS 시그널 프레임의 저장·복원과 eip 고치기, jmp_buf 여섯 단어와 longjmp 의 반환값 1 을 확인했다")
