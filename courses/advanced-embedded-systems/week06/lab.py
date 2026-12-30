# 6주차: 레이어 우선순위와 bbappend 해석기 — 어느 레시피가 뽑히고, 어떤 bbappend 가 어떤 순서로 붙는가
LAYERS = {"meta": 5, "meta-vendor": 7, "meta-custom": 10}        # BBFILE_PRIORITY
# (레이어, 파일 이름, 그 파일이 하는 일: (변수, 연산, 값) 목록)
FILES = [
    ("meta", "busybox_1.36.1.bb", [("SRC_URI", "=", "busybox-1.36.1.tar.bz2"), ("SYSLOG", "=", "on")]),
    ("meta-vendor", "busybox_%.bbappend", [("SRC_URI", "append", "file://vendor.cfg"), ("SYSLOG", "=", "off")]),
    ("meta-custom", "busybox_1.36.%.bbappend", [("SRC_URI", "append", "file://custom.cfg"), ("SYSLOG", "=", "on")]),
    ("meta-custom", "busybox_1.35.%.bbappend", [("SRC_URI", "append", "file://old.cfg")]),
    ("meta-vendor", "hello_1.2.bb", [("SRC_URI", "=", "hello-1.2.tar.gz")]),
    ("meta-custom", "hello_1.0.bb", [("SRC_URI", "=", "hello-1.0.tar.gz")]),
    ("meta-custom", "linux-myboard_%.bbappend", [("SRC_URI", "append", "file://debug.cfg")]),
]


def split(filename):
    name, version = filename.rsplit(".", 1)[0].split("_")
    return name, version


def version_key(version):
    return tuple(int(x) for x in version.split("."))


def matches(append_version, recipe_version):
    """% 는 버전의 뒷부분 아무 문자열과 맞는다."""
    return recipe_version.startswith(append_version.split("%")[0]) if "%" in append_version else append_version == recipe_version


def select(pn):
    """같은 이름의 레시피가 여럿이면 우선순위가 높은 레이어가 먼저, 그 안에서는 높은 버전."""
    found = [(LAYERS[layer], version_key(split(f)[1]), layer, f) for layer, f, _ in FILES if f.endswith(".bb") and split(f)[0] == pn]
    return max(found)[2:] if found else None


def appends_for(pn, version):
    """맞는 bbappend 를 레이어 우선순위가 낮은 것부터 적용한다 (높은 쪽이 마지막에 말한다)."""
    found = [(LAYERS[layer], layer, f) for layer, f, _ in FILES
             if f.endswith(".bbappend") and split(f)[0] == pn and matches(split(f)[1], version)]
    return [(layer, f) for _, layer, f in sorted(found)]


def resolve(pn):
    layer, recipe = select(pn)
    chain = [(layer, recipe)] + appends_for(pn, split(recipe)[1])
    values = {}
    for item in chain:
        for var, op, value in next(ops for l, f, ops in FILES if (l, f) == item):
            values[var] = values[var] + " " + value if op == "append" else value
    return chain, values


def dangling():
    recipes = [split(f) for _, f, _ in FILES if f.endswith(".bb")]
    return [f"{layer}/{f}" for layer, f, _ in FILES if f.endswith(".bbappend")
            and not any(pn == split(f)[0] and matches(split(f)[1], pv) for pn, pv in recipes)]


results = {}
for pn in ("busybox", "hello"):
    chain, values = results[pn] = resolve(pn)
    print(f"{pn}: " + " -> ".join(f"{layer}/{f}" for layer, f in chain))
    for var, value in values.items():
        print(f"    {var:8} = \"{value}\"")
print("짝이 없는 bbappend:", dangling())

assert [f for _, f in results["busybox"][0]] == ["busybox_1.36.1.bb", "busybox_%.bbappend", "busybox_1.36.%.bbappend"]
assert results["busybox"][1] == {"SRC_URI": "busybox-1.36.1.tar.bz2 file://vendor.cfg file://custom.cfg", "SYSLOG": "on"}
assert results["hello"][0] == [("meta-custom", "hello_1.0.bb")]
assert dangling() == ["meta-custom/busybox_1.35.%.bbappend", "meta-custom/linux-myboard_%.bbappend"]
print("PASS busybox 에는 bbappend 둘이 우선순위 7, 10 순서로 붙고, hello 는 버전이 낮아도 우선순위 10 인 레이어의 1.0 이 뽑힌다")
