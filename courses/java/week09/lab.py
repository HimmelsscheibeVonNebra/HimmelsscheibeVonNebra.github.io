# 9주차 모형: default 메서드 선택 규칙, 정책 합성(andThen), sealed 타입의 switch 빠짐 검사
# 컴파일러가 하는 판정 세 가지를 표와 함수로 옮겼다. 실제 컴파일러의 오류 문구는 다르다.
TYPES = {   # 이름: (종류, 상위 클래스, 구현·확장하는 인터페이스, label() 을 직접 가지고 있는가)
    "Printable": ("interface", None, [], True),
    "Loanable": ("interface", None, [], True),
    "Renewable": ("interface", None, ["Loanable"], True),
    "Item": ("class", None, [], True),
    "A": ("class", None, ["Printable"], False),
    "B": ("class", None, ["Loanable", "Renewable"], False),
    "C": ("class", "Item", ["Printable"], False),
    "D": ("class", None, ["Printable", "Loanable"], False),
    "E": ("class", None, ["Printable", "Loanable"], True),
}

def supers(itf):                       # 인터페이스의 모든 상위 인터페이스
    out = set()
    for s in TYPES[itf][2]:
        out |= {s} | supers(s)
    return out

def resolve(cls):
    """label() 을 호출하면 어느 타입의 구현이 실행되는가."""
    c = cls
    while c:                           # 규칙 1: 클래스(상위 클래스 포함)의 메서드가 이긴다
        if TYPES[c][3]:
            return c
        c = TYPES[c][1]
    cands, c = set(), cls
    while c:
        for i in TYPES[c][2]:
            cands |= {j for j in {i} | supers(i) if TYPES[j][3]}
        c = TYPES[c][1]
    best = {i for i in cands if not any(i in supers(j) for j in cands)}   # 규칙 2: 더 구체적인 쪽
    return best.pop() if len(best) == 1 else "컴파일 오류(충돌: 재정의 필요)"   # 규칙 3

print("클래스  implements               label() 의 주인")
for cls in "ABCDE":
    kind, sup, itfs, own = TYPES[cls]
    print(f"{cls:<6}  {', '.join(itfs) + (' / extends ' + sup if sup else ''):<24} {resolve(cls)}")
assert [resolve(c) for c in "ABCE"] == ["Printable", "Renewable", "Item", "E"]
assert resolve("D").startswith("컴파일 오류")

def and_then(first, second):           # default DiscountPolicy andThen(DiscountPolicy next)
    return lambda price: second(first(price))

ten_off = lambda price: price * 90 // 100
minus500 = lambda price: max(0, price - 500)
a, b = and_then(ten_off, minus500)(10000), and_then(minus500, ten_off)(10000)
print(f"10% 뒤 500원: {a}원   500원 뒤 10%: {b}원   300원에 500원 할인: {minus500(300)}원")
assert (a, b) == (8500, 8550)

PERMITS = {"Member": ["StudentMember", "Faculty", "Guest"], "Shape": ["Circle", "Rect", "Triangle"]}
LIMIT = {"StudentMember": 5, "Faculty": 10, "Guest": 2}

def check_switch(sealed, cases):       # default 없는 switch 가 모든 경우를 다루는지 검사
    missing = [t for t in PERMITS[sealed] if t not in cases]
    return "통과" if not missing else f"컴파일 오류: {', '.join(missing)} 를 다루지 않음"

print("switch(member) 세 경우:", check_switch("Member", LIMIT), "/ 한도", LIMIT)
print("switch(shape) 두 경우 :", check_switch("Shape", ["Circle", "Rect"]))
assert check_switch("Member", LIMIT) == "통과" and "Triangle" in check_switch("Shape", ["Circle", "Rect"])
print("PASS default 선택 규칙 5가지, 10000원 -> 8500원, 빠진 case 는 컴파일 오류")
