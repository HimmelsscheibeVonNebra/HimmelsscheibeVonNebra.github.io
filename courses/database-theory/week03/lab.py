# 3주차 · 조인과 나눗셈, 그리고 같은 질의를 튜플 관계 해석으로 쓴다
CUSTOMER = [{"custid": 1, "name": "박지성"}, {"custid": 2, "name": "김연아"}, {"custid": 3, "name": "장미란"},
            {"custid": 4, "name": "추신수"}, {"custid": 5, "name": "박세리"}]
ORDERS = [{"orderid": o, "custid": c, "bookid": b} for o, c, b in
          [(1, 1, 1), (2, 1, 3), (3, 2, 5), (4, 3, 6), (5, 4, 7), (6, 1, 2), (7, 4, 8), (8, 3, 10), (9, 2, 10), (10, 3, 8)]]
BOOK = [{"bookid": b, "publisher": p} for b, p in
        [(1, "굿스포츠"), (2, "나무수"), (3, "대한미디어"), (4, "대한미디어"), (5, "굿스포츠"), (6, "굿스포츠"),
         (7, "이상미디어"), (8, "이상미디어"), (9, "삼성당"), (10, "Pearson")]]
PUBLISHER = "이상미디어"                                  # 나눗셈의 제수: 이 출판사의 모든 도서


def natural_join(r, s):
    common = set(r[0]) & set(s[0])
    return [{**x, **y} for x in r for y in s if all(x[a] == y[a] for a in common)]


def left_outer_join(r, s):
    common = set(r[0]) & set(s[0])
    only_s = [a for a in s[0] if a not in common]
    out = []
    for x in r:
        matches = [{**x, **y} for y in s if all(x[a] == y[a] for a in common)]
        out += matches or [{**x, **{a: None for a in only_s}}]    # 짝이 없으면 NULL 로 채운다
    return out


def semijoin(r, s):
    common = set(r[0]) & set(s[0])
    return [x for x in r if any(all(x[a] == y[a] for a in common) for y in s)]


def divide(r, s, a, b):
    """r(a, b) ÷ s(b): s 의 모든 b 값과 짝지어진 a 값."""
    pairs = {(t[a], t[b]) for t in r}
    need = {t[b] for t in s}
    return sorted(x for x in {p[0] for p in pairs} if all((x, y) in pairs for y in need))


joined = natural_join(CUSTOMER, ORDERS)
outer = left_outer_join(CUSTOMER, ORDERS)
print("Customer ⋈ Orders        :", len(joined), "튜플")
print("Customer ⟕ Orders        :", len(outer), "튜플, NULL 로 채워진 고객:",
      [t["name"] for t in outer if t["orderid"] is None])
print("Customer ⋉ Orders        :", [t["name"] for t in semijoin(CUSTOMER, ORDERS)])
three = natural_join(natural_join(CUSTOMER, ORDERS), BOOK)
print("세 릴레이션 조인의 속성 :", sorted(three[0]), "/", len(three), "튜플")

target = [b for b in BOOK if b["publisher"] == PUBLISHER]
quotient = divide(ORDERS, target, "custid", "bookid")
print(f"{PUBLISHER} 도서 {[b['bookid'] for b in target]} 를 모두 주문한 고객:", quotient)

# 나눗셈은 기본 연산으로 쓸 수 있다: π_a(r) − π_a((π_a(r) × s) − r)
pa = {t["custid"] for t in ORDERS}
missing = {(c, b["bookid"]) for c in pa for b in target} - {(t["custid"], t["bookid"]) for t in ORDERS}
print("  빠진 (고객, 도서) 쌍:", sorted(missing))
assert sorted(pa - {c for c, _ in missing}) == quotient == [4]

# 튜플 관계 해석: { c | Customer(c) ∧ ¬∃o (Orders(o) ∧ o.custid = c.custid) }
calc_no_order = [c["name"] for c in CUSTOMER if not any(o["custid"] == c["custid"] for o in ORDERS)]
# { c | Customer(c) ∧ ∀b (b ∈ target → ∃o (Orders(o) ∧ o.custid = c.custid ∧ o.bookid = b.bookid)) }
calc_all = [c["custid"] for c in CUSTOMER
            if all(any(o["custid"] == c["custid"] and o["bookid"] == b["bookid"] for o in ORDERS) for b in target)]
print("해석 ¬∃ (주문 없는 고객):", calc_no_order, " 해석 ∀ (모두 주문):", calc_all)
algebra_no_order = [c["name"] for c in CUSTOMER if c not in semijoin(CUSTOMER, ORDERS)]   # Customer − (Customer ⋉ Orders)
assert calc_no_order == algebra_no_order == ["박세리"] and calc_all == quotient
assert len(joined) == 10 and len(outer) == 11 and len(three) == 10
assert len(semijoin(CUSTOMER, ORDERS)) == 4
print("PASS 조인 10튜플, 외부 조인 11튜플, 나눗셈 결과 [4], 대수와 해석의 답이 같다")
