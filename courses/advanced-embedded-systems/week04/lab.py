# 4주차: 레시피 해석기 — 파일 이름에서 PN·PV 를 얻고, SRC_URI 를 분류하고, 체크섬과 작업 디렉터리를 구한다
import hashlib
import re

FILENAME = "hello_1.0.bb"
TARBALL = b"hello-1.0 source archive\n"            # 내려받은 파일의 내용이라고 본다
RECIPE = '''
SUMMARY = "인사말을 출력하는 예제"
LICENSE = "MIT"
SRC_URI = "https://example.com/releases/hello-${PV}.tar.gz \\
           file://0001-fix-greeting.patch \\
           file://hello.conf"
SRC_URI[sha256sum] = "5f6985d422ef602dd00d94be19403a8d14f3202d4e9d9513a17f188daedb5a4b"
DEPENDS = "zlib"
'''
BASE = {"TMPDIR": "/build/tmp", "MULTIMACH_TARGET_SYS": "core2-64-poky-linux",
        "WORKDIR": "${TMPDIR}/work/${MULTIMACH_TARGET_SYS}/${PN}/${PV}", "BP": "${PN}-${PV}",
        "UNPACKDIR": "${WORKDIR}/sources", "S": "${UNPACKDIR}/${BP}", "B": "${S}", "D": "${WORKDIR}/image",
        "T": "${WORKDIR}/temp"}


def parse(filename, text):
    d = dict(BASE)
    d["PN"], d["PV"] = filename.removesuffix(".bb").split("_")          # 이름_버전.bb
    for var, flag, value in re.findall(r'^(\w+)(?:\[(\w+)\])?\s*=\s*"(.*?)"$', text.replace("\\\n", " "), re.M):
        d[f"{var}[{flag}]" if flag else var] = " ".join(value.split())
    return d


def expand(d, name):
    text = d[name]
    while "${" in text:
        text = re.sub(r"\$\{(\w+)\}", lambda m: d[m.group(1)], text)
    return text


def classify(uri):
    """SRC_URI 한 항목을 어느 태스크가 어떻게 다루는가."""
    scheme, rest = uri.split("://", 1)
    if scheme == "file":
        return "do_patch 가 적용" if rest.endswith((".patch", ".diff")) else "do_unpack 이 복사"
    return "SRCREV 로 고정" if scheme == "git" else "체크섬 검사 뒤 do_unpack 이 풀기"


def do_fetch(d, data):
    actual = hashlib.sha256(data).hexdigest()
    return actual == d["SRC_URI[sha256sum]"], actual


d = parse(FILENAME, RECIPE)
print(f"PN={d['PN']}  PV={d['PV']}  LICENSE={d['LICENSE']}  DEPENDS={d['DEPENDS']}")
kinds = {}
for uri in expand(d, "SRC_URI").split():
    kinds[uri] = classify(uri)
    print(f"  {uri:48} {kinds[uri]}")
for name in ("WORKDIR", "S", "B", "D", "T"):
    print(f"  {name:8} = {expand(d, name)}")
ok, digest = do_fetch(d, TARBALL)
bad, other = do_fetch(d, TARBALL + b"!")
print(f"do_fetch 원본   : sha256 {digest[:12]}… 일치={ok}")
print(f"do_fetch 변조본 : sha256 {other[:12]}… 일치={bad}")

assert (d["PN"], d["PV"]) == ("hello", "1.0")
assert list(kinds) == ["https://example.com/releases/hello-1.0.tar.gz", "file://0001-fix-greeting.patch", "file://hello.conf"]
assert list(kinds.values()) == ["체크섬 검사 뒤 do_unpack 이 풀기", "do_patch 가 적용", "do_unpack 이 복사"]
assert expand(d, "S") == "/build/tmp/work/core2-64-poky-linux/hello/1.0/sources/hello-1.0"
assert expand(d, "D") == "/build/tmp/work/core2-64-poky-linux/hello/1.0/image"
assert ok and not bad and classify("git://git.example.com/hello.git;protocol=https;branch=main") == "SRCREV 로 고정"
print("PASS hello_1.0.bb -> PN=hello, PV=1.0, S 는 …/hello/1.0/sources/hello-1.0, 1바이트만 달라도 do_fetch 가 실패한다")
