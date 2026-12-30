# 2주차: 설정 파일을 읽는 순서와 늦은 변수 확장 — MACHINE 하나가 경로와 아키텍처를 바꾼다
import re

TOPDIR = "/home/user/poky/build"
ARCH_OF = {"qemux86-64": "x86_64", "qemuarm64": "aarch64", "qemuarm": "arm"}   # conf/machine/<MACHINE>.conf 가 정하는 값
# (파일, 변수, 연산자, 값) — 위에서 아래로 읽는다
STATEMENTS = [
    ("bblayers.conf", "BBLAYERS", "=", "meta meta-poky meta-yocto-bsp"),
    ("bitbake.conf", "TMPDIR", "?=", "${TOPDIR}/tmp"),
    ("bitbake.conf", "DEPLOY_DIR", "?=", "${TMPDIR}/deploy"),
    ("bitbake.conf", "DEPLOY_DIR_IMAGE", "?=", "${DEPLOY_DIR}/images/${MACHINE}"),
    ("local.conf", "MACHINE", "??=", "qemux86-64"),          # bitbake.conf 가 중간에 local.conf 를 include 한다
    ("local.conf", "DISTRO", "?=", "poky"),
    ("local.conf", "DL_DIR", "?=", "/srv/yocto/downloads"),
    ("bitbake.conf 뒷부분", "DL_DIR", "?=", "${TOPDIR}/downloads"),
]


def parse(statements, env=None):
    """값은 확장하지 않은 문자열 그대로 저장한다.  반환: (값, 값을 정한 곳)"""
    values, origin, weak = {"TOPDIR": TOPDIR}, {"TOPDIR": "빌드 디렉터리"}, {}
    for var, value in (env or {}).items():
        values[var], origin[var] = value, "환경 변수"
    for file, var, op, value in statements:
        if op == "??=":
            weak[var] = (value, file)                 # 약한 기본값: 끝까지 아무도 안 정했을 때만
        elif op == "=" or var not in values:          # ?= 는 비어 있을 때만 넣는다
            values[var], origin[var] = value, file
    for var, (value, file) in weak.items():
        if var not in values:
            values[var], origin[var] = value, file + " (??=)"
    values["TARGET_ARCH"], origin["TARGET_ARCH"] = ARCH_OF[values["MACHINE"]], f"machine/{values['MACHINE']}.conf"
    return values, origin


def expand(name, values):
    """${VAR} 는 값을 쓰는 순간에 푼다 (늦은 확장)."""
    text = values[name]
    while "${" in text:
        text = re.sub(r"\$\{(\w+)\}", lambda m: values[m.group(1)], text)
    return text


SHOW = ["MACHINE", "DISTRO", "TARGET_ARCH", "TMPDIR", "DL_DIR", "DEPLOY_DIR_IMAGE"]
results = {}
for label, env in (("기본", {}), ("MACHINE=qemuarm64 bitbake ...", {"MACHINE": "qemuarm64"})):
    values, origin = parse(STATEMENTS, env)
    results[label] = {name: expand(name, values) for name in SHOW}
    print(f"[{label}]")
    for name in SHOW:
        print(f"  {name:17} = {results[label][name]:52} <- {origin[name]}")

base, arm = results["기본"], results["MACHINE=qemuarm64 bitbake ..."]
assert base["MACHINE"] == "qemux86-64" and base["TARGET_ARCH"] == "x86_64"
assert base["DEPLOY_DIR_IMAGE"] == "/home/user/poky/build/tmp/deploy/images/qemux86-64"
assert arm["DEPLOY_DIR_IMAGE"] == "/home/user/poky/build/tmp/deploy/images/qemuarm64" and arm["TARGET_ARCH"] == "aarch64"
changed = [name for name in SHOW if base[name] != arm[name]]
print("MACHINE 을 바꾸면 달라지는 변수:", changed)
assert changed == ["MACHINE", "TARGET_ARCH", "DEPLOY_DIR_IMAGE"]
print("PASS MACHINE 의 ??= 기본값은 qemux86-64, 환경 변수로 qemuarm64 를 주면 배포 경로와 아키텍처가 함께 바뀐다")
