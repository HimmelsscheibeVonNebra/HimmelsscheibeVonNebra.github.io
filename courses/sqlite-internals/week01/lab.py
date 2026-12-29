# 1주차 실습: 생성 파일 파이프라인 모형 (main.mk 의 규칙을 줄여 옮긴 것)
# 목표 파일 -> 그것을 만드는 데 쓰는 입력 파일
RULES = {
    "lemon":          ["tool/lemon.c"],
    "parse.c":        ["src/parse.y", "lemon", "tool/lempar.c"],
    "parse.h":        ["parse.c"],
    "mkkeywordhash":  ["tool/mkkeywordhash.c"],
    "keywordhash.h":  ["mkkeywordhash"],
    "opcodes.h":      ["parse.h", "src/vdbe.c", "tool/mkopcodeh.tcl"],
    "sqlite3.c":      ["parse.c", "keywordhash.h", "opcodes.h", "src/tokenize.c",
                       "src/vdbe.c", "tool/mksqlite3c.tcl"],
    "sqlite3":        ["sqlite3.c", "src/shell.c.in"],
}
CHANGED = "src/parse.y"          # 바꿔 볼 값: 고친 원본 파일


def build_order():
    """의존 관계를 따라 '먼저 만들어야 하는 것부터' 줄 세운다(위상 정렬)."""
    order, seen = [], set()

    def visit(target):
        if target in seen or target not in RULES:
            return
        seen.add(target)
        for dep in RULES[target]:
            visit(dep)
        order.append(target)

    for target in RULES:
        visit(target)
    return order


def rebuild_set(changed):
    """changed 를 고쳤을 때 다시 만들어야 하는 목표를 순서대로 돌려준다."""
    stale = {changed}
    result = []
    for target in build_order():
        if stale & set(RULES[target]):
            stale.add(target)
            result.append(target)
    return result


ORDER = build_order()
print("전체 빌드 순서:", " -> ".join(ORDER))
print()
print(f"{'고친 파일':<24} 다시 만들어지는 목표")
for src in ["src/parse.y", "tool/mkkeywordhash.c", "src/vdbe.c", "src/tokenize.c", "tool/lemon.c"]:
    print(f"{src:<24} {', '.join(rebuild_set(src))}")

# 생성물을 직접 고치면: 다음에 원본이 바뀌어 재생성될 때 덮어쓰인다.
files = {"parse.c": "lemon 이 만든 내용"}
files["parse.c"] = "손으로 고친 내용"
if "parse.c" in rebuild_set("src/parse.y"):
    files["parse.c"] = "lemon 이 만든 내용"
print()
print("parse.y 를 고친 뒤 parse.c =", files["parse.c"])

assert ORDER.index("lemon") < ORDER.index("parse.c") < ORDER.index("opcodes.h") < ORDER.index("sqlite3.c")
assert rebuild_set("src/parse.y") == ["parse.c", "parse.h", "opcodes.h", "sqlite3.c", "sqlite3"]
assert rebuild_set("tool/mkkeywordhash.c") == ["mkkeywordhash", "keywordhash.h", "sqlite3.c", "sqlite3"]
assert rebuild_set("src/tokenize.c") == ["sqlite3.c", "sqlite3"]
assert files["parse.c"] == "lemon 이 만든 내용"
print(f"PASS {CHANGED} 를 고치면 {len(rebuild_set(CHANGED))}개 목표가 다시 만들어진다")
