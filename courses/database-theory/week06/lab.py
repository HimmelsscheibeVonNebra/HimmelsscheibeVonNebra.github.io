# 6주차 · ER 스키마를 관계 스키마로 사상한다
ENTITIES = {                                              # 개체: 키 속성, 일반 속성, 다중값 속성
    "학과": {"key": ["학과코드"], "attrs": ["학과명"], "multi": []},
    "학생": {"key": ["학번"], "attrs": ["이름"], "multi": ["전화"]},
    "과목": {"key": ["과목번호"], "attrs": ["과목명", "학점"], "multi": []},
    "교수": {"key": ["교수번호"], "attrs": ["교수명"], "multi": []},
}
WEAK = {"분반": {"owner": "과목", "partial_key": ["분반번호"], "attrs": ["강의실"]}}   # 약한 개체
RELATIONSHIPS = [                                         # (이름, 왼쪽, 오른쪽, 대응 수, 관계 속성)
    ("소속", "학생", "학과", "N:1", []),
    ("학과장", "학과", "교수", "1:1", ["임명일"]),
    ("수강", "학생", "과목", "M:N", ["성적"]),
    ("선수", "과목", "과목", "M:N", []),                   # 순환 관계: 과목의 선수 과목
]


def map_er(entities, weak, relationships):
    schema = {}                                           # 릴레이션 이름 -> {"attrs", "pk", "fk"}
    for name, e in entities.items():                      # 1. 강한 개체 → 릴레이션
        schema[name] = {"attrs": e["key"] + e["attrs"], "pk": list(e["key"]), "fk": []}
        for m in e["multi"]:                              # 2. 다중값 속성 → 별도 릴레이션
            schema[f"{name}_{m}"] = {"attrs": e["key"] + [m], "pk": e["key"] + [m], "fk": [(e["key"], name)]}
    for name, w in weak.items():                          # 3. 약한 개체 → 소유자 키 + 부분 키
        owner_key = entities[w["owner"]]["key"]
        schema[name] = {"attrs": owner_key + w["partial_key"] + w["attrs"],
                        "pk": owner_key + w["partial_key"], "fk": [(owner_key, w["owner"])]}
    for name, left, right, card, attrs in relationships:
        lk, rk = entities[left]["key"], entities[right]["key"]
        if card == "M:N":                                 # 4. M:N → 두 키를 합친 새 릴레이션
            rk2 = [f"{name}_{a}" for a in rk] if left == right else rk     # 순환 관계는 역할 이름으로 개명
            schema[name] = {"attrs": lk + rk2 + attrs, "pk": lk + rk2, "fk": [(lk, left), (rk2, right)]}
        else:                                             # 5. N:1, 1:1 → N 쪽(왼쪽)에 외래키를 넣는다
            fk = [f"{name}_{a}" for a in rk]
            schema[left]["attrs"] += fk + attrs
            schema[left]["fk"].append((fk, right))
    return schema


schema = map_er(ENTITIES, WEAK, RELATIONSHIPS)
for name, r in schema.items():
    cols = ", ".join(("_" + a + "_") if a in r["pk"] else a for a in r["attrs"])
    fks = "; ".join(f"({', '.join(cols_)}) → {ref}" for cols_, ref in r["fk"]) or "-"
    print(f"{name}({cols})   외래키: {fks}")
n_fk = sum(len(r["fk"]) for r in schema.values())
print(f"개체 {len(ENTITIES)} + 약한 개체 {len(WEAK)} + 관계 {len(RELATIONSHIPS)} → 릴레이션 {len(schema)}개, 외래키 {n_fk}개")

assert len(schema) == 8 and n_fk == 8
assert schema["수강"]["pk"] == ["학번", "과목번호"] and "성적" in schema["수강"]["attrs"]
assert schema["분반"]["pk"] == ["과목번호", "분반번호"]
assert schema["학생"]["attrs"] == ["학번", "이름", "소속_학과코드"] and "전화" not in schema["학생"]["attrs"]
assert schema["선수"]["pk"] == ["과목번호", "선수_과목번호"]
for r in schema.values():                                 # 모든 외래키는 참조되는 릴레이션의 기본키 길이와 같다
    assert set(r["pk"]) <= set(r["attrs"])
    for cols_, ref in r["fk"]:
        assert len(cols_) == len(schema[ref]["pk"]) and set(cols_) <= set(r["attrs"])
print("PASS ER 요소 9개가 릴레이션 8개와 외래키 8개로 사상되었다")
