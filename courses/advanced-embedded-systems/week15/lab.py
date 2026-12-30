# 15주차: 라이선스 매니페스트 거르기와 CVE 요약 — 이미지에 무엇이 들어가고, 무엇을 공개하고, 무엇이 남았는가
from fnmatch import fnmatch

INCOMPATIBLE_LICENSE = "GPL-3.0* LGPL-3.0* AGPL-3.0*"
LICENSE_FLAGS_ACCEPTED = ""                       # 예: "commercial"
COPYLEFT = ["GPL*", "LGPL*", "AGPL*"]             # 소스를 함께 내놓아야 하는 라이선스
# (패키지, LICENSE, LICENSE_FLAGS)
PACKAGES = [
    ("busybox", "GPL-2.0-only & bzip2-1.0.4", ""), ("glibc", "GPL-2.0-only & LGPL-2.1-or-later", ""),
    ("zlib", "Zlib", ""), ("dropbear", "MIT & BSD-3-Clause & BSD-2-Clause & PD", ""),
    ("bash", "GPL-3.0-or-later", ""), ("readline", "GPL-3.0-or-later", ""),
    ("libdual", "GPL-3.0-only | MIT", ""), ("hello", "MIT", ""), ("codec-x", "Proprietary", "commercial"),
]
# (패키지, 취약점 번호(가상), 상태, 점수)
CVES = [("busybox", "CVE-A", "Patched", 7.5), ("busybox", "CVE-B", "Unpatched", 9.8), ("zlib", "CVE-C", "Unpatched", 5.3),
        ("dropbear", "CVE-D", "Ignored", 8.1), ("bash", "CVE-E", "Unpatched", 7.8), ("glibc", "CVE-F", "Patched", 6.5)]


def matches(name, patterns):
    return any(fnmatch(name, p) for p in patterns)


def usable_licenses(expression, incompatible):
    """'|' 는 둘 중 하나를 고를 수 있고, '&' 는 모두 지켜야 한다.  쓸 수 있는 선택지의 라이선스 목록을 돌려준다."""
    for choice in expression.split("|"):
        names = [n.strip() for n in choice.split("&")]
        if not any(matches(n, incompatible) for n in names):
            return names
    return None


def manifest(packages, incompatible, accepted):
    kept, excluded = [], []
    for name, expression, flags in packages:
        licenses = usable_licenses(expression, incompatible.split())
        if licenses is None:
            excluded.append((name, "INCOMPATIBLE_LICENSE"))
        elif flags and flags not in accepted.split():
            excluded.append((name, f"LICENSE_FLAGS={flags}"))
        else:
            kept.append((name, licenses))
    return kept, excluded


kept, excluded = manifest(PACKAGES, INCOMPATIBLE_LICENSE, LICENSE_FLAGS_ACCEPTED)
print("PACKAGE NAME   LICENSE (고른 선택지)                       소스 공개")
for name, licenses in kept:
    print(f"{name:14} {' & '.join(licenses):43} {'예' if any(matches(n, COPYLEFT) for n in licenses) else '-'}")
print("제외:", excluded)
names = [name for name, _ in kept]
sources = [name for name, licenses in kept if any(matches(n, COPYLEFT) for n in licenses)]
in_image = [c for c in CVES if c[0] in names]
count = {status: sum(1 for c in in_image if c[2] == status) for status in ("Patched", "Unpatched", "Ignored")}
todo = sorted((c for c in in_image if c[2] == "Unpatched"), key=lambda c: -c[3])
print("CVE 요약:", count, "| 먼저 볼 것:", [(c[0], c[1], c[3]) for c in todo])
with_flag, _ = manifest(PACKAGES, INCOMPATIBLE_LICENSE, "commercial")
no_filter, _ = manifest(PACKAGES, "", "commercial")
print(f"패키지 수: 기본 {len(kept)}, commercial 허용 {len(with_flag)}, 거르지 않으면 {len(no_filter)}")

assert names == ["busybox", "glibc", "zlib", "dropbear", "libdual", "hello"]
assert excluded == [("bash", "INCOMPATIBLE_LICENSE"), ("readline", "INCOMPATIBLE_LICENSE"), ("codec-x", "LICENSE_FLAGS=commercial")]
assert dict(kept)["libdual"] == ["MIT"] and sources == ["busybox", "glibc"]
assert count == {"Patched": 2, "Unpatched": 2, "Ignored": 1} and [c[1] for c in todo] == ["CVE-B", "CVE-C"]
assert (len(kept), len(with_flag), len(no_filter)) == (6, 7, 9) and dict(no_filter)["libdual"] == ["GPL-3.0-only"]
print("PASS 9개 가운데 6개가 남고 bash·readline·codec-x 가 빠진다. 소스 공개 대상은 busybox 와 glibc, 남은 CVE 는 2건")
