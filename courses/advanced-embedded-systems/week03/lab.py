# 3주차: BitBake 변수 연산자 평가기 — =, ?=, ??=, :=, +=, =+, .=, =., :append, :prepend, :remove, override
import re


def evaluate(statements, overrides=()):
    """문장을 순서대로 읽고, 최종 값을 돌려주는 함수 get 을 반환한다."""
    d, weak, later = {}, {}, []                       # later: 값을 쓸 때 적용할 (변수, 종류, 조건, 값)

    def active(name, kind):
        return [v for n, k, cond, v in later if (n, k) == (name, kind) and (cond is None or cond in overrides)]

    def get(name):
        value = d.get(name, weak.get(name))
        for o in overrides:                           # OVERRIDES 의 오른쪽일수록 우선한다
            value = d.get(f"{name}:{o}", value)
        if value is None:
            return None
        value = "".join(active(name, "prepend")) + value + "".join(active(name, "append"))
        value = re.sub(r"\$\{(\w+)\}", lambda m: get(m.group(1)) or "", value)
        removed = " ".join(active(name, "remove")).split()
        return " ".join(w for w in value.split() if w not in removed) if removed else value

    for key, op, value in statements:
        name, _, tag = key.partition(":")
        kind, _, cond = tag.partition(":")
        if kind in ("append", "prepend", "remove"):
            later.append((name, kind, cond or None, value))
        elif op == "??=":
            weak[key] = value                         # 마지막 ??= 가 남는다
        elif op == "?=":
            d.setdefault(key, value)                  # 처음 ?= 가 남는다
        elif op == ":=":
            d[key] = re.sub(r"\$\{(\w+)\}", lambda m: get(m.group(1)) or "", value)   # 지금 확장
        elif op == "=":
            d[key] = value
        else:
            old = d.get(key, "")
            d[key] = {"+=": old + " " + value, "=+": value + " " + old, ".=": old + value, "=.": value + old}[op]
    return get


SERIAL = [("SERIAL_CONSOLES", "=", "115200;ttyS0"), ("SERIAL_CONSOLES:qemuarm64", "=", "115200;ttyAMA0"),
          ("SERIAL_CONSOLES:append:qemuarm64", "=", " 115200;hvc0")]
IMAGE = [("IMAGE_INSTALL", "=", "busybox dropbear nano"), ("IMAGE_INSTALL:remove", "=", "nano"),
         ("IMAGE_INSTALL", "+=", "nano htop")]
# (설명, 문장들, OVERRIDES, 볼 변수, 기대하는 값)
CASES = [
    ("?= 두 번", [("A", "?=", "1"), ("A", "?=", "2")], (), "A", "1"),
    ("??= 두 번", [("A", "??=", "1"), ("A", "??=", "2")], (), "A", "2"),
    ("??= 뒤 ?=", [("A", "??=", "1"), ("A", "?=", "2")], (), "A", "2"),
    ("+= 와 :append", [("A", "=", "a"), ("A:append", "=", " c"), ("A", "+=", "b")], (), "A", "a b c"),
    ("+= 뒤의 =", [("A", "+=", "x"), ("A", "=", "y")], (), "A", "y"),
    (":append 뒤의 =", [("A:append", "=", " x"), ("A", "=", "y")], (), "A", "y x"),
    ("=+ 와 =.", [("A", "=", "b"), ("A", "=+", "a"), ("A", "=.", "0")], (), "A", "0a b"),
    (":= 즉시 확장", [("V", "=", "1"), ("NOW", ":=", "${V}"), ("V", "=", "2")], (), "NOW", "1"),
    ("= 늦은 확장", [("V", "=", "1"), ("LATER", "=", "${V}"), ("V", "=", "2")], (), "LATER", "2"),
    (":remove", IMAGE, (), "IMAGE_INSTALL", "busybox dropbear htop"),
    ("override 불일치", SERIAL, ("x86-64", "qemux86-64"), "SERIAL_CONSOLES", "115200;ttyS0"),
    ("override 일치", SERIAL, ("aarch64", "qemuarm64"), "SERIAL_CONSOLES", "115200;ttyAMA0 115200;hvc0"),
]

print(f"{'경우':16} {'OVERRIDES':20} {'변수':16} 최종 값")
for label, statements, overrides, name, expected in CASES:
    value = evaluate(statements, overrides)(name)
    print(f"{label:16} {':'.join(overrides) or '-':20} {name:16} \"{value}\"")
    assert value == expected, (label, value)
print(f"PASS {len(CASES)}개 경우 통과: :append 는 뒤의 = 에도 살아남고, :remove 는 맨 마지막에 적용된다")
