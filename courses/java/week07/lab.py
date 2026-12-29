# 7주차 모형: 가상 메서드 표(vtable)로 보는 동적 디스패치, 오버로딩, static, 생성자 순서
# 클래스마다 "메서드 이름 -> 구현" 표를 만든다. 실제 JVM 의 표 구조를 단순화한 것이다.
from math import pi

CLASSES = {
    "Shape": {"super": None,
              "methods": {"name": lambda o: "도형", "area": lambda o: 0.0,
                          "describe": lambda o: f"{call(o, 'name')} 넓이 {call(o, 'area'):.2f}"},
              "static": {"kind": "Shape.kind"}},
    "Circle": {"super": "Shape",
               "methods": {"name": lambda o: "원", "area": lambda o: pi * o["r"] ** 2},
               "static": {"kind": "Circle.kind"}},
    "Rect": {"super": "Shape",
             "methods": {"name": lambda o: "사각형", "area": lambda o: o["w"] * o["h"]}, "static": {}},
}
log = []

def chain(cls):                                   # 최상위 클래스부터 자신까지
    return (chain(CLASSES[cls]["super"]) if CLASSES[cls]["super"] else []) + [cls]

def vtable(cls):                                  # 부모 표를 복사하고 재정의한 칸만 바꾼다
    table = {}
    for c in chain(cls):
        for name in CLASSES[c]["methods"]:
            table[name] = c
    return table

def new(cls, **fields):                           # 생성자는 상위 클래스부터 실행된다
    for c in chain(cls):
        log.append(f"{c} 생성자")
    return {"class": cls, **fields}

def call(obj, name):                              # 인스턴스 메서드: 실제 객체의 클래스로 찾는다
    owner = vtable(obj["class"])[name]
    return CLASSES[owner]["methods"][name](obj)

def call_static(static_type, name):               # static 메서드: 변수의 선언 타입으로 정해진다
    return next(CLASSES[c]["static"][name] for c in reversed(chain(static_type)) if name in CLASSES[c]["static"])

def overload(static_type):                        # print(Shape) 와 print(Circle) 중 컴파일 때 고른다
    return f"print({static_type})"

for cls in CLASSES:
    print(f"{cls:<7} vtable: {vtable(cls)}")
shapes = [("Shape", new("Circle", r=1.0)), ("Shape", new("Rect", w=2.0, h=3.0)), ("Circle", new("Circle", r=2.0))]
print("생성자 호출 순서:", log[:2])
print("선언 타입  실제 클래스  describe()            kind()        print(x)")
for static_type, obj in shapes:
    print(f"{static_type:<9}  {obj['class']:<10}  {call(obj, 'describe'):<20}  "
          f"{call_static(static_type, 'kind'):<12}  {overload(static_type)}")
total = sum(call(o, "area") for _, o in shapes[:2])
print(f"Shape[] 앞의 두 도형 넓이 합: {total:.2f}")

assert vtable("Circle") == {"name": "Circle", "area": "Circle", "describe": "Shape"}
assert log[:2] == ["Shape 생성자", "Circle 생성자"]
assert call(shapes[0][1], "describe") == "원 넓이 3.14"            # Shape 의 코드가 Circle 의 메서드를 부른다
assert call_static("Shape", "kind") == "Shape.kind" and overload("Shape") == "print(Shape)"
assert call_static("Rect", "kind") == "Shape.kind" and round(total, 2) == 9.14
print("PASS 재정의는 실제 객체가, 오버로딩과 static 은 선언 타입이 정한다 (넓이 합 9.14)")
