# 10주차: 머신 설정이 커널을 고른다 — MACHINEOVERRIDES, COMPATIBLE_MACHINE, PREFERRED_PROVIDER, PREFERRED_VERSION
import re

# conf/machine/<이름>.conf 의 내용
MACHINES = {
    "qemuarm64": {"MACHINEOVERRIDES": "qemuall:qemuarm64", "PREFERRED_PROVIDER_virtual/kernel": "linux-yocto",
                  "PREFERRED_VERSION_linux-yocto": "6.6%"},
    "myboard": {"MACHINEOVERRIDES": "mysoc:myboard", "PREFERRED_PROVIDER_virtual/kernel": "linux-myboard"},
    "otherboard": {"MACHINEOVERRIDES": "mysoc:otherboard", "PREFERRED_PROVIDER_virtual/kernel": "linux-myboard",
                   "PREFERRED_VERSION_linux-myboard": "6.1%"},
}
# (PN, PV, PROVIDES, DEFAULT_PREFERENCE, COMPATIBLE_MACHINE)
RECIPES = [
    ("linux-yocto", "6.6.50", "virtual/kernel", 0, "^(qemuarm64|qemux86-64)$"),
    ("linux-yocto", "6.12.9", "virtual/kernel", 0, "^(qemuarm64|qemux86-64)$"),
    ("linux-yocto-dev", "6.14", "virtual/kernel", -1, "^(qemuarm64|qemux86-64)$"),
    ("linux-myboard", "6.1.80", "virtual/kernel", 0, "^myboard$"),
    ("linux-myboard", "6.6.20", "virtual/kernel", 0, "^mysoc$"),
]
# 변수[override] — 머신 override 가 붙은 값
SERIAL = {"": "115200;ttyS0", "qemuall": "115200;ttyAMA0", "mysoc": "115200;ttymxc0", "myboard": "115200;ttymxc1"}


def version_key(version):
    return tuple(int(x) for x in version.split("."))


def compatible(pattern, overrides):
    """base.bbclass 처럼 MACHINEOVERRIDES 의 각 항목에 정규식을 re.match 로 맞춰 본다."""
    return any(re.match(pattern, o) for o in overrides)


def select(machine, target="virtual/kernel"):
    conf = MACHINES[machine]
    overrides = conf["MACHINEOVERRIDES"].split(":")
    provider = conf[f"PREFERRED_PROVIDER_{target}"]
    found = [r for r in RECIPES if r[0] == provider and r[2] == target]
    usable = [r for r in found if compatible(r[4], overrides)]
    skipped = [r[1] for r in found if r not in usable]
    wanted = conf.get(f"PREFERRED_VERSION_{provider}")
    preferred = [r for r in usable if wanted and r[1].startswith(wanted.rstrip("%"))]
    note = f"경고: {wanted} 가 없어 기본 선택으로 돌아감" if wanted and not preferred else ""
    usable = preferred or usable
    best = max(usable, key=lambda r: (r[3], version_key(r[1])))
    return provider, best[1], skipped, note


def resolve(values, overrides):
    value = values[""]
    for o in overrides:                                # 오른쪽 override 가 이긴다
        value = values.get(o, value)
    return value


print(f"{'MACHINE':11} {'virtual/kernel':20} {'건너뛴 버전':12} {'SERIAL_CONSOLES':17} 비고")
picked = {}
for machine, conf in MACHINES.items():
    provider, version, skipped, note = select(machine)
    serial = resolve(SERIAL, conf["MACHINEOVERRIDES"].split(":"))
    picked[machine] = (provider, version, serial)
    print(f"{machine:11} {provider + '_' + version:20} {','.join(skipped) or '-':12} {serial:17} {note}")

assert picked["qemuarm64"] == ("linux-yocto", "6.6.50", "115200;ttyAMA0")
assert picked["myboard"] == ("linux-myboard", "6.6.20", "115200;ttymxc1")
assert picked["otherboard"] == ("linux-myboard", "6.6.20", "115200;ttymxc0")
assert select("otherboard")[2] == ["6.1.80"] and select("otherboard")[3].startswith("경고")
assert compatible("myboard", ["mysoc", "myboard2"]) and not compatible("^myboard$", ["mysoc", "myboard2"])
print("PASS qemuarm64 는 linux-yocto 6.6.50, myboard 와 otherboard 는 linux-myboard 6.6.20, 콘솔은 가장 오른쪽 override 가 정한다")
