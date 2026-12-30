# 7주차: 패키지 나누기 — do_install 이 D 에 놓은 파일을 PACKAGES 순서대로 FILES 패턴에 맞춰 배정한다
from fnmatch import fnmatch

PN = "libfoo"
# D 아래의 파일과 크기(KiB)
INSTALLED = {"/usr/bin/foo-tool": 24, "/usr/bin/.debug/foo-tool": 96, "/usr/lib/libfoo.so.1.2.0": 180,
             "/usr/lib/libfoo.so.1": 0, "/usr/lib/libfoo.so": 0, "/usr/lib/.debug/libfoo.so.1.2.0": 640,
             "/usr/lib/libfoo.a": 260, "/usr/lib/pkgconfig/foo.pc": 1, "/usr/include/foo.h": 12,
             "/usr/share/doc/libfoo/README": 8, "/usr/share/man/man1/foo-tool.1": 4, "/etc/foo.conf": 1,
             "/opt/foo/extra.dat": 50}
PACKAGES = ["-dbg", "-staticdev", "-dev", "-doc", "-bin", ""]          # PACKAGE_BEFORE_PN = "${PN}-bin"
FILES = {"-dbg": ["*/.debug"], "-staticdev": ["/usr/lib/*.a"],
         "-dev": ["/usr/include", "/usr/lib/lib*.so", "/usr/lib/pkgconfig"],
         "-doc": ["/usr/share/doc", "/usr/share/man"], "-bin": ["/usr/bin/*"],
         "": ["/usr/bin/*", "/usr/lib/lib*.so.*", "/etc"]}


def owner(path, files):
    """PACKAGES 의 앞에서부터 보아, 패턴이 파일이나 그 위 디렉터리와 맞는 첫 패키지가 가져간다."""
    parts = path.split("/")
    candidates = ["/".join(parts[:i]) for i in range(2, len(parts) + 1)]      # /usr, /usr/bin, /usr/bin/foo-tool
    for suffix in PACKAGES:
        if any(fnmatch(c, pattern) for pattern in files[suffix] for c in candidates):
            return PN + suffix
    return None


def split_packages(files):
    result = {PN + suffix: [] for suffix in PACKAGES}
    unshipped = []
    for path in INSTALLED:
        package = owner(path, files)
        (result[package] if package else unshipped).append(path)
    return result, unshipped


def report(result):
    sizes = {}
    for package, paths in result.items():
        sizes[package] = sum(INSTALLED[p] for p in paths)
        print(f"  {package:17} {len(paths)}개 {sizes[package]:>5}K  " + " ".join(p.rsplit('/', 1)[1] for p in paths))
    return sizes


result, unshipped = split_packages(FILES)
print("기본 FILES 로 나눈 결과")
sizes = report(result)
print("  어느 패키지에도 안 들어간 파일 (QA: installed-vs-shipped):", unshipped)
assert unshipped == ["/opt/foo/extra.dat"]
assert result["libfoo-bin"] == ["/usr/bin/foo-tool"] and result["libfoo-dev"][0] == "/usr/lib/libfoo.so"
assert result["libfoo"] == ["/usr/lib/libfoo.so.1.2.0", "/usr/lib/libfoo.so.1", "/etc/foo.conf"]
assert sizes == {"libfoo-dbg": 736, "libfoo-staticdev": 260, "libfoo-dev": 13, "libfoo-doc": 12, "libfoo-bin": 24, "libfoo": 181}

fixed = dict(FILES)
fixed[""] = FILES[""] + ["/opt/foo"]                                  # FILES:${PN} += "/opt/foo"
result, unshipped = split_packages(fixed)
print('FILES:${PN} += "/opt/foo" 뒤')
sizes = report(result)
total = sum(INSTALLED.values())
print(f"  D 전체 {total}K 가운데 타깃에 libfoo 만 설치하면 {sizes['libfoo']}K, libfoo-bin 까지 {sizes['libfoo'] + sizes['libfoo-bin']}K")
assert unshipped == [] and sizes["libfoo"] == 231 and total == 1276
print("PASS D 의 1276K 가운데 libfoo 패키지는 231K, 디버그 정보 736K 와 헤더·정적 라이브러리는 타깃에 가지 않는다")
