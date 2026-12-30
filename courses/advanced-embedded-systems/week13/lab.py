# 13주차: 태스크 서명과 공유 상태 캐시 — 입력이 같으면 서명이 같고, 서명이 같으면 다시 만들지 않는다
import hashlib

ORDER = ["zlib", "libfoo", "app"]                                  # DEPENDS 순서
DEPENDS = {"zlib": [], "libfoo": ["zlib"], "app": ["libfoo"]}
TASKS = ["fetch", "compile", "populate_sysroot", "package"]        # 레시피 안의 순서
USES = {"fetch": ["SRC_URI"], "compile": ["CFLAGS"], "populate_sysroot": [], "package": []}   # 태스크가 읽는 변수
VARS = {"zlib": {"SRC_URI": "zlib-1.3.tar.gz", "CFLAGS": "-O2"},
        "libfoo": {"SRC_URI": "libfoo-2.0.tar.gz", "CFLAGS": "-O2"},
        "app": {"SRC_URI": "app-1.0.tar.gz", "CFLAGS": "-O2"}}
GLOBAL = {"DL_DIR": "/srv/downloads"}                              # 서명에서 빼는 변수 (결과물에 영향이 없다)


def signatures(variables):
    """서명 = sha256(태스크 이름 + 읽는 변수의 값 + 앞 태스크의 서명 + 의존 레시피의 서명)"""
    sig = {}
    for recipe in ORDER:
        previous = ""
        for task in TASKS:
            h = hashlib.sha256(f"{recipe}:{task}".encode())
            for var in USES[task]:
                h.update(f"{var}={variables[recipe][var]}".encode())
            h.update(previous.encode())
            if task == "compile":                                  # 빌드 의존성의 sysroot 출력이 입력이다
                for dep in DEPENDS[recipe]:
                    h.update(sig[f"{dep}:populate_sysroot"].encode())
            previous = sig[f"{recipe}:{task}"] = h.hexdigest()
    return sig


def build(label, variables, cache):
    """캐시에 없는 서명의 태스크만 실행하고 결과를 캐시에 넣는다.  반환: 실행한 태스크 목록"""
    sig = signatures(variables)
    ran = [task for task, s in sig.items() if s not in cache]
    cache.update(sig.values())
    print(f"{label:28} 재사용 {len(sig) - len(ran):>2}  실행 {len(ran):>2}  캐시 {len(cache):>2}개  " + " ".join(ran[:3]) + (" …" if len(ran) > 3 else ""))
    return ran


def changed(recipe, var, value):
    variables = {r: dict(v) for r, v in VARS.items()}
    variables[recipe][var] = value
    return variables


cache = set()
first = build("처음 빌드", VARS, cache)
again = build("그대로 다시", VARS, cache)
GLOBAL["DL_DIR"] = "/mnt/disk2/downloads"
moved = build("DL_DIR 만 바꿈", VARS, cache)
flags = build("libfoo CFLAGS = -Os", changed("libfoo", "CFLAGS", "-Os"), cache)
back = build("libfoo CFLAGS 를 되돌림", VARS, cache)
source = build("zlib SRC_URI 를 1.3.1 로", changed("zlib", "SRC_URI", "zlib-1.3.1.tar.gz"), cache)
sig = signatures(VARS)
print("서명 예: zlib:compile", sig["zlib:compile"][:12], "/ app:compile", sig["app:compile"][:12])

assert len(first) == 12 and again == [] and moved == [] and back == []
assert flags == ["libfoo:compile", "libfoo:populate_sysroot", "libfoo:package", "app:compile", "app:populate_sysroot", "app:package"]
assert len(source) == 10 and "libfoo:fetch" not in source and "app:fetch" not in source
assert len(cache) == 28 and signatures(VARS) == sig
print("PASS CFLAGS 를 바꾸면 libfoo 와 app 의 태스크 6개만 다시 돌고, 값을 되돌리면 12개 모두 캐시에서 온다")
