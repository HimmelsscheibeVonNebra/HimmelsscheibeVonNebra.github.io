# 14주차 · 이미지 레이어 캐시 모형(줄 순서와 빌드 시간)과 Compose 의 시작 순서
import hashlib

COST = {"FROM": 0, "WORKDIR": 0, "COPY": 1, "RUN": 40, "CMD": 0}     # 모형이 가정한 단계별 시간(초)
CMD = 'CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]'
DOCKERFILES = {
    "A 소스 먼저": ["FROM python:3.12-slim", "WORKDIR /app", "COPY . .",
                 "RUN pip install -r requirements.txt", CMD],
    "B 의존성 먼저": ["FROM python:3.12-slim", "WORKDIR /app", "COPY requirements.txt .",
                  "RUN pip install -r requirements.txt", "COPY . .", CMD],
}
FILES_V1 = {"requirements.txt": "fastapi\nsqlalchemy\n", "main.py": "print('v1')"}
FILES_V2 = dict(FILES_V1, **{"main.py": "print('v2')"})              # 소스 한 줄만 고쳤다

def build(dockerfile, files, cache):
    parent, seconds, marks = "", 0, []
    for line in dockerfile:
        op, _, arg = line.partition(" ")
        copied = ""
        if op == "COPY":                             # COPY 는 복사할 파일 내용까지 캐시 키에 들어간다
            source = arg.split()[0]
            copied = "".join(f"{n}={files[n]};" for n in sorted(files) if source in (".", n))
        key = hashlib.sha256((parent + line + copied).encode()).hexdigest()[:8]
        hit = key in cache                           # 부모 레이어와 명령이 같으면 다시 만들지 않는다
        cache.add(key)
        seconds += 0 if hit else COST[op]
        marks.append(f"{op}:{'캐시' if hit else '실행'}")
        parent = key                                 # 한 번 어긋나면 그 아래는 모두 새 키가 된다
    return seconds, marks

times = {}
for name, dockerfile in DOCKERFILES.items():
    cache = set()
    first, _ = build(dockerfile, FILES_V1, cache)
    again, _ = build(dockerfile, FILES_V1, cache)
    changed, marks = build(dockerfile, FILES_V2, cache)
    times[name] = (first, again, changed)
    print(f"[{name}] 첫 빌드 {first}초, 그대로 다시 {again}초, main.py 수정 후 {changed}초")
    print("    수정 후:", "  ".join(marks))

# Compose: depends_on 은 시작 순서를 정한다 (준비가 끝났는지까지 기다리게 하려면 healthcheck 조건이 필요)
SERVICES = {"api": ["db", "redis"], "worker": ["redis", "db"], "db": [], "redis": []}

def start_order(services):                           # 의존하는 서비스가 모두 시작된 것부터 시작한다
    started = []
    while len(started) < len(services):
        ready = sorted(s for s, deps in services.items() if s not in started and all(d in started for d in deps))
        if not ready:
            raise ValueError("순환 의존")
        started += ready
        print("  시작:", ", ".join(ready))
    return started

print("\ndocker compose up 의 시작 순서")
order = start_order(SERVICES)

assert times["A 소스 먼저"] == (41, 0, 41) and times["B 의존성 먼저"] == (42, 0, 1)
assert order == ["db", "redis", "api", "worker"]
try:
    start_order({"api": ["db"], "db": ["api"]})
    raise AssertionError("순환을 찾지 못했다")
except ValueError:
    pass
print("PASS main.py 를 고친 뒤 재빌드가 A 는 41초, B 는 1초이고 시작 순서는 db·redis 다음 api·worker")
