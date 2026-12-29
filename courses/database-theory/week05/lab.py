# 5주차 · NULL 과 3값 논리, NOT IN 과 NOT EXISTS 의 차이
T, F, U = True, False, None                               # 참, 거짓, 알 수 없음(UNKNOWN)
NAME = {T: "T", F: "F", U: "U"}
CUSTOMER = [(1, "박지성", "000-5000-0001"), (2, "김연아", "000-6000-0001"), (3, "장미란", "000-7000-0001"),
            (4, "추신수", "000-8000-0001"), (5, "박세리", None)]
ORDER_CUSTIDS = [1, 1, 2, 3, 4, 1, 4, 3, 2, 3, None]      # 마지막은 고객 번호가 기록되지 않은 주문


def NOT(a):
    return U if a is U else (not a)


def AND(a, b):
    if a is F or b is F:
        return F
    return U if a is U or b is U else T


def OR(a, b):
    if a is T or b is T:
        return T
    return U if a is U or b is U else F


def eq(a, b):                                             # 비교 연산: 한쪽이라도 NULL 이면 UNKNOWN
    return U if a is None or b is None else a == b


def where(rows, pred):                                    # WHERE 는 참인 행만 남긴다 (UNKNOWN 은 버린다)
    return [r for r in rows if pred(r) is T]


def IN(x, values):                                        # x IN (v1, v2, …) = (x=v1) OR (x=v2) OR …
    result = F
    for v in values:
        result = OR(result, eq(x, v))
    return result


print(" a  b | AND OR | NOT a")
for a in (T, U, F):
    for b in (T, U, F):
        print(f" {NAME[a]}  {NAME[b]} |  {NAME[AND(a, b)]}   {NAME[OR(a, b)]} |   {NAME[NOT(a)]}")
assert AND(U, F) is F and OR(U, T) is T and AND(U, T) is U and OR(U, F) is U and NOT(U) is U

mine = "000-5000-0001"
r1 = where(CUSTOMER, lambda r: eq(r[2], None))            # phone = NULL
r2 = where(CUSTOMER, lambda r: r[2] is None)              # phone IS NULL
r3 = where(CUSTOMER, lambda r: eq(r[2], mine))            # phone = '…0001'
r4 = where(CUSTOMER, lambda r: NOT(eq(r[2], mine)))       # phone <> '…0001'
r5 = where(CUSTOMER, lambda r: OR(eq(r[2], mine), NOT(eq(r[2], mine))))   # p OR NOT p
print("phone = NULL:", len(r1), "행 / phone IS NULL:", len(r2), "행")
print("phone = x:", len(r3), "행 / phone <> x:", len(r4), "행 / 둘의 OR:", len(r5), "행 (전체 5행)")
assert (len(r1), len(r2), len(r3), len(r4), len(r5)) == (0, 1, 1, 3, 4)

phones = [r[2] for r in CUSTOMER]
print("COUNT(*) =", len(phones), " COUNT(phone) =", sum(p is not None for p in phones))
assert (len(phones), sum(p is not None for p in phones)) == (5, 4)

# 주문한 적 없는 고객: NOT IN 과 NOT EXISTS
print("custid  IN(…)  NOT IN  NOT EXISTS")
not_in, not_exists = [], []
for custid, name, _ in CUSTOMER:
    member = IN(custid, ORDER_CUSTIDS)
    exists = any(eq(c, custid) is T for c in ORDER_CUSTIDS)   # 부속질의의 WHERE 가 참인 행이 있는가
    print(f"{custid:6d}  {NAME[member]:>5s}  {NAME[NOT(member)]:>6s}  {NAME[not exists]:>10s}")
    if NOT(member) is T:
        not_in.append(name)
    if not exists:
        not_exists.append(name)
print("NOT IN 결과:", not_in, " NOT EXISTS 결과:", not_exists)
assert not_in == [] and not_exists == ["박세리"]
clean = [c for c in ORDER_CUSTIDS if c is not None]       # 부속질의에 WHERE custid IS NOT NULL 을 더하면
assert [n for c, n, _ in CUSTOMER if NOT(IN(c, clean)) is T] == ["박세리"]
print("PASS UNKNOWN 은 WHERE 를 통과하지 못하고, NULL 이 든 목록의 NOT IN 은 빈 결과가 된다")
