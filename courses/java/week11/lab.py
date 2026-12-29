# 11주차 모형: 타입 소거, ArrayList 의 용량 증가, 순회 중 수정 감지(modCount)
# 컴파일 때의 타입 검사와 실행 때의 객체를 분리해 놓았다. 용량 규칙은 OpenJDK 구현의 old + old/2 를 따른다.
ADD_COUNT = 34                         # 빈 리스트에 넣을 원소 수
ITEMS = "abc"                          # 순회하면서 하나씩 지워 볼 목록


def compile_set(type_arg, value):      # Box<T>.set(value): 컴파일러가 타입 인자로 검사한다
    actual = type(value).__name__.replace("str", "String").replace("int", "Integer")
    if type_arg is not None and actual != type_arg:
        return f"컴파일 오류: {actual} 값은 Box<{type_arg}> 에 넣을 수 없다"
    return "통과" if type_arg else "통과(원시 타입 경고)"

def get_with_cast(box, target):        # 소거 뒤 get() 은 Object 를 돌려주고, 호출한 쪽에 캐스트가 들어간다
    actual = type(box["value"]).__name__.replace("str", "String").replace("int", "Integer")
    if actual != target:
        raise TypeError(f"ClassCastException: {actual} cannot be cast to {target}")
    return box["value"]

box = {"class": "Box", "value": "java"}            # new Box<String>(): 실행 때는 그냥 Box
print("Box<String>.set(42) :", compile_set("String", 42))
print("raw Box .set(42)    :", compile_set(None, 42))
box["value"] = 42                                  # 원시 타입 변수로 넣으면 컴파일러가 막지 못한다
try:
    get_with_cast(box, "String")                   # String s = box.get();
except TypeError as e:
    print("String s = box.get():", e)
assert compile_set("String", 42).startswith("컴파일 오류") and compile_set("String", "a") == "통과"

class ArrayList:
    def __init__(self, items=()):
        self.capacity, self.data, self.mod_count, self.grows = 0, [], 0, []
        for x in items:
            self.add(x)

    def add(self, x):
        if len(self.data) == self.capacity:        # 가득 차면 더 큰 배열로 옮긴다
            self.capacity = 10 if self.capacity == 0 else self.capacity + (self.capacity >> 1)
            self.grows.append(self.capacity)
        self.data.append(x)
        self.mod_count += 1

    def remove(self, x):
        self.data.remove(x)
        self.mod_count += 1

    def for_each(self, victim):                    # for (String s : list) if (s.equals(victim)) list.remove(s);
        expected, cursor, seen = self.mod_count, 0, []
        while cursor != len(self.data):            # hasNext()
            if self.mod_count != expected:         # next() 의 검사
                return seen, "ConcurrentModificationException"
            s = self.data[cursor]
            cursor += 1
            seen.append(s)
            if s == victim:
                self.remove(s)
        return seen, "예외 없음"

nums = ArrayList(range(ADD_COUNT))
print(f"원소 {ADD_COUNT}개를 add 하는 동안의 용량:", nums.grows)
assert nums.grows[:5] == [10, 15, 22, 33, 49][:len(nums.grows)]
print("삭제 대상  방문한 원소        결과                              남은 목록")
outcome = {}
for victim in ITEMS:
    todo = ArrayList(ITEMS)
    seen, result = todo.for_each(victim)
    outcome[victim] = result
    print(f"{victim:<8}  {str(seen):<17}  {result:<32}  {todo.data}")
assert [v for v, r in outcome.items() if r == "예외 없음"] == [ITEMS[-2]]   # 끝에서 두 번째만 예외가 없다
assert [s for s in "abc" if s != "a"] == ["b", "c"]   # list.removeIf(s -> s.equals("a")) 는 안전하다
print("PASS 소거 뒤 캐스트에서 ClassCastException, 용량 10→15→22→33→49, a 와 c 삭제는 CME")
