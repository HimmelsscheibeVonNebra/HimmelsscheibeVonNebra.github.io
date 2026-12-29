# 3주차 · 공연 리소스의 CRUD 를 메모리 딕셔너리로 구현하고 메서드별 멱등성을 확인한다
import copy

CREATE_FIELDS = ("title", "genre", "price")          # ShowCreate: 생성·전체 교체 때 모두 필요
RESPONSE_FIELDS = ("id",) + CREATE_FIELDS            # ShowResponse: 내부 메모(memo)는 내보내지 않는다
store, last_id = {}, [0]

def error(status, code, message):                    # 모든 오류가 같은 모양을 쓴다
    return status, {"error": {"code": code, "message": message}}

def respond(status, row):
    return status, {k: row[k] for k in RESPONSE_FIELDS}

def create(body):                                    # POST /shows
    if any(f not in body for f in CREATE_FIELDS):
        return error(422, "VALIDATION_ERROR", "title, genre, price 가 모두 필요합니다")
    last_id[0] += 1
    store[last_id[0]] = {"id": last_id[0], "memo": "관리자 메모", **{f: body[f] for f in CREATE_FIELDS}}
    return respond(201, store[last_id[0]])

def read(show_id):                                   # GET /shows/{show_id}
    if show_id not in store:
        return error(404, "SHOW_NOT_FOUND", f"공연 {show_id} 이 없습니다")
    return respond(200, store[show_id])

def replace(show_id, body):                          # PUT: 전체를 바꾼다
    if show_id not in store:
        return error(404, "SHOW_NOT_FOUND", f"공연 {show_id} 이 없습니다")
    if any(f not in body for f in CREATE_FIELDS):
        return error(422, "VALIDATION_ERROR", "PUT 은 모든 필드를 보내야 합니다")
    store[show_id].update({f: body[f] for f in CREATE_FIELDS})
    return respond(200, store[show_id])

def patch(show_id, body):                            # PATCH: 보낸 값만 반영한다
    if show_id not in store:
        return error(404, "SHOW_NOT_FOUND", f"공연 {show_id} 이 없습니다")
    store[show_id].update({f: v for f, v in body.items() if f in CREATE_FIELDS})
    return respond(200, store[show_id])

def delete(show_id):                                 # DELETE: 본문 없이 204
    if show_id not in store:
        return error(404, "SHOW_NOT_FOUND", f"공연 {show_id} 이 없습니다")
    del store[show_id]
    return 204, None

HAMLET = {"title": "햄릿", "genre": "play", "price": 40000}
print("create :", create(HAMLET))
print("read   :", read(1))
print("patch  :", patch(1, {"price": 45000}))
print("put    :", replace(1, {"title": "햄릿", "price": 50000}))
print("read 9 :", read(9))
assert read(1)[1] == {"id": 1, "title": "햄릿", "genre": "play", "price": 45000} and "memo" in store[1]

CALLS = {"POST": lambda: create(HAMLET),
         "PUT": lambda: replace(1, {"title": "햄릿", "genre": "play", "price": 60000}),
         "PATCH": lambda: patch(1, {"price": 70000}),
         "DELETE": lambda: delete(1)}
base = (copy.deepcopy(store), last_id[0])
print("\n메서드  1회째 2회째  1회 후 공연 수  2회 후 공연 수  멱등")
idempotent = {}
for method, call in CALLS.items():
    store.clear(); store.update(copy.deepcopy(base[0])); last_id[0] = base[1]
    first = call()[0]; once = copy.deepcopy(store)
    second = call()[0]; twice = copy.deepcopy(store)
    idempotent[method] = once == twice               # 한 번 한 것과 두 번 한 것의 서버 상태가 같은가
    print(f"{method:<7} {first}    {second}    {len(once):^14} {len(twice):^14} {idempotent[method]}")

assert idempotent == {"POST": False, "PUT": True, "PATCH": True, "DELETE": True}
assert replace(1, {"title": "햄릿"})[0] == 404 and create({"title": "캣츠"})[0] == 422
print("PASS POST 만 멱등이 아니고 PUT·PATCH(값 지정)·DELETE 는 두 번 보내도 상태가 같다")
