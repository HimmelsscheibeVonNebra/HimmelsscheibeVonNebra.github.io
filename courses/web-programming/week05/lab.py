# 5주차 · 스코프 체인과 클로저, var 와 let, 프로토타입 체인 — 자바스크립트 엔진이 이름을 찾는 방식의 모형
class Env:                                           # 스코프 하나 = 변수 표 + 바깥 스코프
    def __init__(self, name, outer=None):
        self.name, self.vars, self.outer = name, {}, outer

    def find(self, key):                             # 안쪽부터 바깥으로 올라가며 찾는다
        env, hops = self, 0
        while env is not None:
            if key in env.vars:
                return env, hops
            env, hops = env.outer, hops + 1
        raise NameError(f"ReferenceError: {key} is not defined")

GLOBAL = Env("전역")
GLOBAL.vars["step"] = 1

def make_counter(label):                             # function makeCounter() { let count = 0; return () => count += step; }
    scope = Env(f"makeCounter({label})", GLOBAL)     # 호출할 때마다 새 스코프가 생긴다
    scope.vars["count"] = 0
    def counter():                                   # 함수는 자신이 만들어진 스코프를 기억한다 = 클로저
        call = Env("counter()", scope)
        owner, _ = call.find("count")
        owner.vars["count"] += call.find("step")[0].vars["step"]
        return owner.vars["count"]
    return counter, scope

a, scope_a = make_counter("a")
b, scope_b = make_counter("b")
calls = [a(), a(), b(), a()]
inner = Env("counter()", scope_a)
print("클로저: a(), a(), b(), a() →", calls)
print(f"  count 는 {inner.find('count')[1]}단계 바깥 '{inner.find('count')[0].name}' 에서, "
      f"step 은 {inner.find('step')[1]}단계 바깥 '{inner.find('step')[0].name}' 에서 찾았다")

def loop(kind):                                      # for (var|let i = 0; i < 3; i++) fns.push(() => i);
    env, fns = Env("i 의 스코프", GLOBAL), []
    env.vars["i"] = 0
    while env.vars["i"] < 3:
        fns.append(lambda env=env: env.find("i")[0].vars["i"])
        if kind == "let":                            # let: 반복마다 새 스코프에 값을 복사한 뒤 증가시킨다
            fresh = Env("i 의 스코프", GLOBAL)
            fresh.vars["i"] = env.vars["i"]
            env = fresh
        env.vars["i"] += 1
    return [f() for f in fns]

print("\n반복문 뒤에 호출한 함수 세 개의 결과")
print("  var i :", loop("var"), " (스코프 하나를 셋이 함께 본다)")
print("  let i :", loop("let"), " (반복마다 스코프가 따로 있다)")

def obj(proto, **props):                             # 객체 = 자기 속성 + [[Prototype]] 링크
    return {"props": props, "proto": proto}

def get(o, key):                                     # 속성 읽기: 없으면 프로토타입으로 올라간다
    hops = 0
    while o is not None:
        if key in o["props"]:
            return o["props"][key], hops
        o, hops = o["proto"], hops + 1
    return "undefined", hops

object_proto = obj(None, toString="function")
animal = obj(object_proto, legs=4, speak="...")
dog = obj(animal, speak="멍멍")
rex = obj(dog, name="렉스")
print("\nrex → dog → animal → Object.prototype → null")
lookups = {key: get(rex, key) for key in ("name", "speak", "legs", "toString", "wings")}
for key, (value, hops) in lookups.items():
    print(f"  rex.{key:<9} = {value!s:<10} ({hops}단계 위)")
rex["props"]["legs"] = 3                             # 쓰기는 항상 자기 속성을 만든다
print(f"  rex.legs = 3 뒤: rex.legs = {get(rex, 'legs')[0]}, animal.legs = {get(animal, 'legs')[0]}")

assert calls == [1, 2, 1, 3] and scope_a.vars["count"] == 3 and scope_b.vars["count"] == 1
assert loop("var") == [3, 3, 3] and loop("let") == [0, 1, 2]
assert lookups["speak"] == ("멍멍", 1) and lookups["legs"] == (4, 2) and lookups["wings"] == ("undefined", 4)
assert get(rex, "legs") == (3, 0) and get(animal, "legs") == (4, 0)
print("PASS 카운터 [1, 2, 1, 3], var [3, 3, 3] / let [0, 1, 2], rex.legs 는 2단계 위 animal 에서 찾았다")
