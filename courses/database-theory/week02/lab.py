# 2주차 · 관계 대수의 기본 연산을 튜플 집합으로 구현한다
# 릴레이션 = (속성 이름 튜플, 튜플의 집합). 집합이므로 중복이 저절로 사라진다.
BOOK = (("bookid", "bookname", "publisher", "price"), {
    (1, "축구의 역사", "굿스포츠", 7000), (2, "축구아는 여자", "나무수", 13000),
    (3, "축구의 이해", "대한미디어", 22000), (4, "골프 바이블", "대한미디어", 35000),
    (5, "피겨 교본", "굿스포츠", 8000), (6, "역도 단계별기술", "굿스포츠", 6000),
    (7, "야구의 추억", "이상미디어", 20000), (8, "야구를 부탁해", "이상미디어", 13000),
    (9, "올림픽 이야기", "삼성당", 7500), (10, "Olympic Champions", "Pearson", 13000)})
IMPORTED = (("bookid", "bookname", "publisher", "price"), {
    (21, "Zen Golf", "Pearson", 12000), (22, "Soccer Skills", "Human Kinetics", 15000)})
ORDERS = (("orderid", "custid", "bookid"), {
    (1, 1, 1), (2, 1, 3), (3, 2, 5), (4, 3, 6), (5, 4, 7), (6, 1, 2), (7, 4, 8), (8, 3, 10), (9, 2, 10), (10, 3, 8)})
MIN_PRICE = 13000


def select(rel, pred):                                   # σ: 조건을 만족하는 튜플만
    schema, rows = rel
    return schema, {r for r in rows if pred(dict(zip(schema, r)))}


def project(rel, attrs):                                 # π: 속성을 고르고 중복을 없앤다
    schema, rows = rel
    idx = [schema.index(a) for a in attrs]
    return tuple(attrs), {tuple(r[i] for i in idx) for r in rows}


def rename(rel, mapping):                                # ρ: 속성 이름만 바꾼다
    schema, rows = rel
    return tuple(mapping.get(a, a) for a in schema), rows


def setop(a, b, op):                                     # ∪, −, ∩ 는 스키마가 같아야 한다(합병 가능)
    assert a[0] == b[0], "합병 가능하지 않다"
    return a[0], {"∪": a[1] | b[1], "−": a[1] - b[1], "∩": a[1] & b[1]}[op]


def product(a, b):                                       # ×: 모든 튜플 쌍
    assert not set(a[0]) & set(b[0]), "속성 이름이 겹치면 먼저 개명한다"
    return a[0] + b[0], {x + y for x in a[1] for y in b[1]}


def show(label, rel):
    print(f"{label:34s} 차수 {len(rel[0])}  튜플 {len(rel[1]):3d}")


expensive = select(BOOK, lambda t: t["price"] >= MIN_PRICE)
publishers = project(BOOK, ["publisher"])
imported_pub = project(IMPORTED, ["publisher"])
show("σ price≥13000 (Book)", expensive)
show("π publisher (Book)", publishers)
show("π publisher (Book ∪ Imported)", project(setop(BOOK, IMPORTED, "∪"), ["publisher"]))
print("  두 목록에 모두 있는 출판사:", sorted(setop(publishers, imported_pub, "∩")[1]))
never = setop(project(BOOK, ["bookid"]), project(ORDERS, ["bookid"]), "−")
show("π bookid(Book) − π bookid(Orders)", never)
print("  한 번도 주문되지 않은 도서 번호:", sorted(b for (b,) in never[1]))
pairs = product(project(BOOK, ["bookid", "price"]), rename(project(ORDERS, ["orderid", "bookid"]), {"bookid": "o_bookid"}))
show("Book × Orders (개명 뒤)", pairs)
matched = select(pairs, lambda t: t["bookid"] == t["o_bookid"])
show("σ bookid=o_bookid (Book × Orders)", matched)

assert len(expensive[1]) == 6 and len(publishers[1]) == 6
assert sorted(b for (b,) in never[1]) == [4, 9]
assert len(pairs[1]) == 100 and len(matched[1]) == 10
both = setop(publishers, imported_pub, "∩")              # 교집합은 차집합 두 번으로 만들 수 있다
assert both == setop(publishers, setop(publishers, imported_pub, "−"), "−") and both[1] == {("Pearson",)}
cheap_then_pub = project(select(BOOK, lambda t: t["price"] < 8000), ["publisher"])
print("  π publisher(σ price<8000(Book)):", sorted(p for (p,) in cheap_then_pub[1]))
assert cheap_then_pub[1] == {("굿스포츠",), ("삼성당",)}
print("PASS 선택·추출·집합 연산·곱·개명으로 질의를 조립했다")
