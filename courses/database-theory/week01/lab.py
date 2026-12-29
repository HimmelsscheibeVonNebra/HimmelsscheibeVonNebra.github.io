# 1주차 · 관계 인스턴스에서 키와 무결성 제약을 검사한다
from itertools import combinations

CUSTOMER = ("custid", "name", "phone")                      # 릴레이션 스키마(속성 이름)
CUSTOMERS = [(1, "박지성", "000-5000-0001"), (2, "김연아", "000-6000-0001"),
             (3, "장미란", "000-7000-0001"), (4, "추신수", "000-8000-0001"), (5, "박세리", None)]
ORDERS = ("orderid", "custid", "bookid", "saleprice")
ORDER_ROWS = [(1, 1, 1, 6000), (2, 1, 3, 21000), (3, 2, 5, 8000), (4, 3, 6, 6000), (5, 4, 7, 20000),
              (6, 1, 2, 12000), (7, 4, 8, 13000), (8, 3, 10, 12000), (9, 2, 10, 7000), (10, 3, 8, 13000)]
NEW_ORDERS = [(11, 5, 9, 7500), (12, 9, 1, 7000), (None, 2, 4, 35000), (3, 4, 4, 35000)]  # 삽입 시도


def unique_on(schema, rows, attrs):
    """이 인스턴스에서 attrs 의 값이 튜플마다 다른가 (수퍼키의 필요조건)."""
    idx = [schema.index(a) for a in attrs]
    seen = {tuple(r[i] for i in idx) for r in rows}
    return len(seen) == len(rows)


def minimal_unique_sets(schema, rows):
    found = []
    for size in range(1, len(schema) + 1):
        for attrs in combinations(schema, size):
            if unique_on(schema, rows, attrs) and not any(set(f) <= set(attrs) for f in found):
                found.append(attrs)
    return found


def check_insert(row, orders, customers):
    """개체 무결성, 키 제약, 참조 무결성 순서로 검사해 위반한 제약 이름을 돌려준다."""
    if row[0] is None:
        return "개체 무결성 위반(기본키가 NULL)"
    if any(r[0] == row[0] for r in orders):
        return "키 제약 위반(기본키 중복)"
    if row[1] is not None and all(c[0] != row[1] for c in customers):
        return "참조 무결성 위반(없는 고객)"
    return "허용"


print(f"Orders: 차수 {len(ORDERS)}, 카디널리티 {len(ORDER_ROWS)}")
for attrs in [("orderid",), ("custid",), ("bookid",), ("custid", "bookid")]:
    print(f"  {'+'.join(attrs):18s} 유일한가: {unique_on(ORDERS, ORDER_ROWS, attrs)}")
candidates = minimal_unique_sets(ORDERS, ORDER_ROWS)
print("이 인스턴스에서 최소로 유일한 속성 집합:", candidates)
assert ("orderid",) in candidates and ("custid", "bookid") in candidates
assert ("custid", "saleprice") in candidates              # 우연히 유일할 뿐, 키로 삼을 이유가 없다

print("삽입 검사:")
results = []
rows = list(ORDER_ROWS)
for row in NEW_ORDERS:
    verdict = check_insert(row, rows, CUSTOMERS)
    results.append(verdict)
    if verdict == "허용":
        rows.append(row)
    print(f"  {row} -> {verdict}")
assert [v[:2] for v in results] == ["허용", "참조", "개체", "키 "]
assert len(rows) == 11

# 같은 고객이 같은 책을 다시 주문하면 (custid, bookid) 는 더 이상 유일하지 않다
rows.append((13, 1, 1, 7000))
print("주문 (13, 1, 1, 7000) 추가 뒤 (custid, bookid) 유일한가:", unique_on(ORDERS, rows, ("custid", "bookid")))
assert not unique_on(ORDERS, rows, ("custid", "bookid")) and unique_on(ORDERS, rows, ("orderid",))
print("PASS 키는 스키마의 약속이고, 인스턴스는 키가 아님만 보여 줄 수 있다")
