# 4주차 · SQL 의 다중집합 의미와 SELECT 문의 논리적 평가 순서
from collections import Counter

BOOK = [{"bookid": b, "publisher": p, "price": pr} for b, p, pr in
        [(1, "굿스포츠", 7000), (2, "나무수", 13000), (3, "대한미디어", 22000), (4, "대한미디어", 35000),
         (5, "굿스포츠", 8000), (6, "굿스포츠", 6000), (7, "이상미디어", 20000), (8, "이상미디어", 13000),
         (9, "삼성당", 7500), (10, "Pearson", 13000)]]
ORDERS = [{"orderid": o, "custid": c, "bookid": b, "saleprice": s} for o, c, b, s in
          [(1, 1, 1, 6000), (2, 1, 3, 21000), (3, 2, 5, 8000), (4, 3, 6, 6000), (5, 4, 7, 20000),
           (6, 1, 2, 12000), (7, 4, 8, 13000), (8, 3, 10, 12000), (9, 2, 10, 7000), (10, 3, 8, 13000)]]
MIN_COUNT = 3                                             # HAVING COUNT(*) >= MIN_COUNT


def query(rows, where=None, group_by=None, having=None, select=None, order_by=None):
    """FROM 의 결과 rows 에 WHERE → GROUP BY → HAVING → SELECT → ORDER BY 순서로 적용한다."""
    if where:
        rows = [r for r in rows if where(r)]
    if group_by:
        groups = {}
        for r in rows:                                    # 같은 그룹 키의 행을 모은다
            groups.setdefault(r[group_by], []).append(r)
        rows = [{group_by: k, "rows": g} for k, g in groups.items()]
        if having:
            rows = [g for g in rows if having(g["rows"])]
    if select:
        rows = [select(r) for r in rows]
    return sorted(rows, key=order_by) if order_by else rows


# SELECT publisher FROM Book  /  SELECT DISTINCT publisher FROM Book
bag = [r["publisher"] for r in BOOK]
print("SELECT publisher         :", len(bag), "행")
print("SELECT DISTINCT publisher:", len(set(bag)), "행,  굿스포츠의 중복도", Counter(bag)["굿스포츠"])

# UNION ALL 은 중복도를 더하고 UNION 은 중복을 없앤다. EXCEPT ALL 은 중복도를 뺀다.
a, b = Counter(o["bookid"] for o in ORDERS), Counter(r["bookid"] for r in BOOK if r["price"] >= 13000)
print("UNION ALL", sum((a + b).values()), "행 / UNION", len(a | b), "행 / INTERSECT", len(a & b),
      "행 / EXCEPT", len(set(a) - set(b)), "행 / EXCEPT ALL", sum((a - b).values()), "행")

# SELECT custid, COUNT(*), SUM(saleprice) FROM Orders GROUP BY custid ORDER BY custid
summary = query(ORDERS, group_by="custid", order_by=lambda r: r[0],
                select=lambda g: (g["custid"], len(g["rows"]), sum(r["saleprice"] for r in g["rows"])))
print("custid  건수   합계")
for custid, n, total in summary:
    print(f"{custid:6d} {n:5d} {total:6d}")

# 같은 질의에 WHERE saleprice >= 8000 과 HAVING COUNT(*) >= 3 을 각각 붙인다
with_where = query(ORDERS, where=lambda r: r["saleprice"] >= 8000, group_by="custid", order_by=lambda r: r[0],
                   select=lambda g: (g["custid"], len(g["rows"])))
with_having = query(ORDERS, group_by="custid", having=lambda g: len(g) >= MIN_COUNT, order_by=lambda r: r[0],
                    select=lambda g: (g["custid"], len(g["rows"])))
print("WHERE saleprice>=8000 뒤 그룹:", with_where)
print(f"HAVING COUNT(*)>={MIN_COUNT}         :", with_having)

# 조인은 행을 늘린다: Book 과 Orders 를 조인한 뒤 SUM(price) 를 구하면 두 번 팔린 책이 두 번 더해진다
joined = [{**bk, **o} for bk in BOOK for o in ORDERS if bk["bookid"] == o["bookid"]]
sum_joined = sum(r["price"] for r in joined)
sum_sold_once = sum(bk["price"] for bk in BOOK if any(o["bookid"] == bk["bookid"] for o in ORDERS))
print("조인 뒤 SUM(price):", sum_joined, " 팔린 책의 정가 합(IN 부속질의):", sum_sold_once)

assert len(bag) == 10 and len(set(bag)) == 6
assert (sum((a + b).values()), len(a | b), len(a & b), len(set(a) - set(b)), sum((a - b).values())) == (16, 9, 5, 3, 5)
assert summary == [(1, 3, 39000), (2, 2, 15000), (3, 3, 31000), (4, 2, 33000)]
assert with_where == [(1, 2), (2, 1), (3, 2), (4, 2)] and with_having == [(1, 3), (3, 3)]
assert (sum_joined, sum_sold_once) == (128000, 102000)
print("PASS 다중집합 10행·집합 6행, 그룹 4개, 조인 중복으로 합계가 26000 커진다")
