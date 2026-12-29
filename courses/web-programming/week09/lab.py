# 9주차 · 폼 제약 검증과 클라이언트 저장소 — 브라우저의 ValidityState 와 localStorage 의 모형
import json
import re

FIELDS = [                                           # <input name=… required minlength=… pattern=… min=… max=…>
    {"name": "email", "type": "email", "required": True},
    {"name": "nickname", "type": "text", "minlength": 2, "pattern": "[a-z0-9_]+"},
    {"name": "seats", "type": "number", "required": True, "min": 1, "max": 4},
    {"name": "memo", "type": "text"},
]
SUBMISSIONS = [
    {"email": "", "nickname": "", "seats": "2", "memo": ""},
    {"email": "kim@example", "nickname": "K", "seats": "5", "memo": ""},
    {"email": "kim-at-example.com", "nickname": "Kim_01", "seats": "0", "memo": "통로 쪽"},
    {"email": "kim@example.com", "nickname": "kim_01", "seats": "3", "memo": ""},
]

def validity(field, value):                          # 걸린 제약의 이름 목록 (ValidityState 의 속성 이름)
    if value == "":                                  # 빈 값은 required 만 검사한다
        return ["valueMissing"] if field.get("required") else []
    flags = []
    if field["type"] == "email" and not re.fullmatch(r"[^@\s]+@[^@\s]+", value):
        flags.append("typeMismatch")
    if "minlength" in field and len(value) < field["minlength"]:
        flags.append("tooShort")
    if "pattern" in field and not re.fullmatch(field["pattern"], value):      # 값 전체가 맞아야 한다
        flags.append("patternMismatch")
    if field["type"] == "number":
        if "min" in field and float(value) < field["min"]:
            flags.append("rangeUnderflow")
        if "max" in field and float(value) > field["max"]:
            flags.append("rangeOverflow")
    return flags

def check_form(values):                              # form.checkValidity(): 하나라도 걸리면 제출하지 않는다
    return {f["name"]: flags for f in FIELDS if (flags := validity(f, values[f["name"]]))}

reports = [check_form(values) for values in SUBMISSIONS]
print("제출  결과   걸린 제약")
for k, report in enumerate(reports, 1):
    print(f" {k}    {'통과' if not report else '거부'}   {report or '-'}")

def js_string(value):                                # JS 가 값을 문자열로 바꾸는 규칙의 일부
    if isinstance(value, list):
        return ",".join(js_string(v) for v in value)
    return "[object Object]" if isinstance(value, dict) else str(value)

class Storage:                                       # localStorage: 키와 값이 모두 문자열이다
    def __init__(self):
        self.items = {}
    def set_item(self, key, value):
        self.items[key] = js_string(value)
    def get_item(self, key):
        return self.items.get(key)                   # 없으면 null(None)

storage = Storage()
state = {"cart": [{"show": 7, "seats": 3}], "theme": "dark", "visits": 1}
storage.set_item("visits", 1)
storage.set_item("raw", state)                       # 객체를 그대로 넣으면 문자열로 바뀌어 내용을 잃는다
storage.set_item("state", json.dumps(state, ensure_ascii=False))     # JSON.stringify
restored = json.loads(storage.get_item("state"))                     # JSON.parse
print("\n키       저장된 문자열")
for key, value in storage.items.items():
    print(f"{key:<8} {value!r}")
wrong = storage.get_item("visits") + "1"             # JS: "1" + 1 → "11"
right = int(storage.get_item("visits")) + 1          # Number("1") + 1 → 2
print(f"방문 횟수 올리기: 문자열 그대로 더하면 {wrong!r}, 숫자로 바꾸면 {right}")
print("없는 키:", storage.get_item("token"))

flag_counts = [sum(len(flags) for flags in r.values()) for r in reports]
assert flag_counts == [1, 3, 3, 0]
assert reports[1] == {"nickname": ["tooShort", "patternMismatch"], "seats": ["rangeOverflow"]}
assert reports[2] == {"email": ["typeMismatch"], "nickname": ["patternMismatch"], "seats": ["rangeUnderflow"]}
assert storage.get_item("raw") == "[object Object]" and restored == state
assert (wrong, right) == ("11", 2) and storage.get_item("token") is None
print(f"PASS 제출 4건 중 1건 통과(걸린 제약 {flag_counts}), 상태는 JSON 문자열로 저장해야 그대로 복원된다")
