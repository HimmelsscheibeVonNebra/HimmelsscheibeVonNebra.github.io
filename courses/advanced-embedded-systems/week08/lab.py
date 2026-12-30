# 8주차(중간 점검): bitbake -e 모형 — 변수에 가해진 연산의 이력을 따라가 잘못된 한 줄을 찾는다
# (파일, 변수, 연산, 값) — 설정 파일(local.conf)을 먼저 읽고, 그다음 레시피와 bbappend 를 읽는다
STATEMENTS = [
    ("conf/local.conf", "IMAGE_INSTALL", "+=", "htop"),
    ("conf/local.conf", "IMAGE_INSTALL", ":append", " dropbear"),
    ("conf/local.conf", "IMAGE_INSTALL", ":append", "nano"),
    ("meta/recipes-core/images/core-image-minimal.bb", "IMAGE_INSTALL", "=", "packagegroup-core-boot"),
    ("meta-custom/recipes-core/images/core-image-minimal.bbappend", "IMAGE_INSTALL", "+=", "hello"),
]
FIXED = [("conf/local.conf", "IMAGE_INSTALL", ":append", " htop"), STATEMENTS[1],
         ("conf/local.conf", "IMAGE_INSTALL", ":append", " nano")] + STATEMENTS[3:]


def evaluate(statements, name):
    """반환: (최종 값, 이력).  이력의 각 줄은 (연산, 파일, 값, 그 연산이 끝까지 살아남았는가)"""
    value, appends, history = None, [], []
    for file, var, op, text in statements:
        if var != name:
            continue
        if op == ":append":
            appends.append(text)                       # 값을 쓸 때 붙인다
        elif op == "=":
            value = text
            history = [(o, f, t, o == ":append") for o, f, t, _ in history]   # 앞선 = 와 += 는 덮어써진다
        elif op == "+=":
            value = (value or "") + " " + text
        history.append((op, file, text, True))
    return value + "".join(appends), history


def show(statements, name):
    value, history = evaluate(statements, name)
    print(f"# ${name} [{len(history)} operations]")
    for op, file, text, alive in history:
        print(f"#   {op:8} {file:58} \"{text}\"" + ("" if alive else "   <- 덮어써짐"))
    print(f'{name}="{value}"')
    return value, history


def lost(history):
    return [(file, text) for _, file, text, alive in history if not alive]


def glued(value, known):
    """알려진 패키지 이름이 아닌 낱말: 공백 없이 붙은 :append 를 의심한다."""
    return [word for word in value.split() if word not in known]


KNOWN = {"packagegroup-core-boot", "hello", "htop", "dropbear", "nano"}
print("[고치기 전]")
value, history = show(STATEMENTS, "IMAGE_INSTALL")
print("사라진 연산 :", lost(history))
print("모르는 낱말 :", glued(value, KNOWN))
assert value == "packagegroup-core-boot hello dropbearnano"
assert lost(history) == [("conf/local.conf", "htop")] and glued(value, KNOWN) == ["dropbearnano"]

print("[고친 뒤]")
value, history = show(FIXED, "IMAGE_INSTALL")
assert value == "packagegroup-core-boot hello htop dropbear nano"
assert lost(history) == [] and glued(value, KNOWN) == []
print("PASS local.conf 의 += 는 레시피의 = 에 덮어써지고, 공백 없는 :append 는 dropbearnano 를 만든다")
