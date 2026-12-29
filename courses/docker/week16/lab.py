# 16주차 실습: 미니 런타임의 권한 축소 - capability 집합과 seccomp 필터 평가기 (모형)
DEFAULT_CAPS = {"CHOWN", "DAC_OVERRIDE", "FSETID", "FOWNER", "MKNOD", "NET_RAW", "SETGID", "SETUID",
                "SETFCAP", "SETPCAP", "NET_BIND_SERVICE", "SYS_CHROOT", "KILL", "AUDIT_WRITE"}
ALL_CAPS = DEFAULT_CAPS | {"SYS_ADMIN", "NET_ADMIN", "SYS_PTRACE", "SYS_BOOT", "SYS_TIME", "SYS_MODULE"}  # 일부만
NEEDS = {"chown": "CHOWN", "mount": "SYS_ADMIN", "sethostname": "SYS_ADMIN", "settimeofday": "SYS_TIME",
         "reboot": "SYS_BOOT"}            # 시스템 콜 -> 커널이 요구하는 capability (없으면 요구 없음)
PROFILE = {"defaultAction": "SCMP_ACT_ERRNO", "syscalls": [
    {"names": ["read", "write", "getpid", "chown", "kill"], "action": "SCMP_ACT_ALLOW"},
    {"names": ["mount", "sethostname", "unshare"], "action": "SCMP_ACT_ALLOW",
     "includes": {"caps": ["CAP_SYS_ADMIN"]}},
    {"names": ["settimeofday"], "action": "SCMP_ACT_ALLOW", "includes": {"caps": ["CAP_SYS_TIME"]}}]}

def capabilities(add=(), drop=(), privileged=False):
    if privileged:
        return set(ALL_CAPS)
    caps = set() if "ALL" in drop else DEFAULT_CAPS - set(drop)
    return caps | (ALL_CAPS if "ALL" in add else set(add))

def build_filter(profile, caps):
    """프로파일의 규칙 중 조건(includes.caps)을 만족하는 것만 모아 허용 목록을 만든다."""
    allowed = set()
    for rule in profile["syscalls"]:
        required = [c.removeprefix("CAP_") for c in rule.get("includes", {}).get("caps", [])]
        if rule["action"] == "SCMP_ACT_ALLOW" and all(c in caps for c in required):
            allowed |= set(rule["names"])
    return allowed

def call(name, caps, allowed):
    """시스템 콜 하나의 판정. allowed 가 None 이면 seccomp=unconfined."""
    if allowed is not None and name not in allowed:
        return "거부(seccomp)"            # 필터는 시스템 콜 진입 시점에 먼저 본다
    if NEEDS.get(name) and NEEDS[name] not in caps:
        return "거부(capability)"
    return "허용"

def init_steps(no_new_privs):             # runc init 이 execve 직전에 밟는 순서
    first = ["no_new_privs 설정"] if no_new_privs else ["seccomp 적재"]
    last = ["seccomp 적재"] if no_new_privs else []
    return ["rootfs 준비", *first, "capability 축소", *last, "exec FIFO 대기", "execve"]

def order_ok(steps):                      # seccomp 적재는 no_new_privs 나 CAP_SYS_ADMIN 이 있어야 한다
    has_admin, no_new_privs = True, False
    for step in steps:
        no_new_privs |= step == "no_new_privs 설정"
        has_admin &= step != "capability 축소"
        if step == "seccomp 적재" and not (no_new_privs or has_admin):
            return False
    return True

CONTAINERS = {"기본": (capabilities(), True), "--cap-drop ALL": (capabilities(drop=["ALL"]), True),
              "--cap-add SYS_ADMIN": (capabilities(add=["SYS_ADMIN"]), True),
              "seccomp=unconfined": (capabilities(), False), "--privileged": (capabilities(privileged=True), False)}
SYSCALLS = ["read", "chown", "mount", "reboot"]
print(f"{'컨테이너':22}caps  " + "  ".join(f"{s:16}" for s in SYSCALLS))
table = {}
for label, (caps, confined) in CONTAINERS.items():
    allowed = build_filter(PROFILE, caps) if confined else None
    table[label] = [call(s, caps, allowed) for s in SYSCALLS]
    print(f"{label:22}{len(caps):4}  " + "  ".join(f"{r:16}" for r in table[label]))
assert len(DEFAULT_CAPS) == 14 and capabilities(drop=["ALL"], add=["NET_BIND_SERVICE"]) == {"NET_BIND_SERVICE"}
assert table["기본"] == ["허용", "허용", "거부(seccomp)", "거부(seccomp)"]
assert table["--cap-drop ALL"][1] == "거부(capability)" and table["--cap-add SYS_ADMIN"][2] == "허용"
assert table["seccomp=unconfined"] == ["허용", "허용", "거부(capability)", "거부(capability)"]
assert table["--privileged"] == ["허용"] * 4
for flag in (False, True):
    print(f"no_new_privs={flag!s:5}:", " -> ".join(init_steps(flag)))
    assert order_ok(init_steps(flag))
assert not order_ok(["rootfs 준비", "capability 축소", "seccomp 적재", "execve"])
print("PASS 기본 14개 capability, mount 는 seccomp 과 capability 두 층에서 막히고, 축소 순서가 검증된다")
