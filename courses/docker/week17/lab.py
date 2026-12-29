# 17주차 실습: Dockerfile 명령 -> 캐시 키 사슬과 캐시 무효화 (BuildKit 을 단순화한 모형)
import hashlib

def h(*parts):
    return hashlib.sha256("\x00".join(parts).encode()).hexdigest()[:12]

def cache_keys(dockerfile, files, base_digests):
    """명령마다 키 = 해시(부모의 키, 명령, [COPY 라면 파일 내용의 해시])."""
    keys, parent = [], ""
    for line in dockerfile:
        op, arg = line.split(" ", 1)
        if op == "FROM":
            key = h("source", base_digests[arg])           # 태그가 아니라 다이제스트가 들어간다
        elif op == "COPY":
            source = arg.split()[0]
            key = h(parent, line, h(files[source]["content"]))   # 수정 시각(mtime)은 키에 없다
        else:
            key = h(parent, line)                          # RUN: 명령 문자열과 입력 상태만 본다
        keys.append(key)
        parent = key
    return keys

def build(dockerfile, files, base_digests, cache):
    result = []
    for line, key in zip(dockerfile, cache_keys(dockerfile, files, base_digests)):
        result.append((line, key, "CACHED" if key in cache else "실행"))
        cache.add(key)
    return result

def executed(result):
    return sum(status == "실행" for _, _, status in result)

GOOD = ["FROM python:3.12", "COPY requirements.txt .", "RUN pip install -r requirements.txt",
        "COPY app.py .", "RUN python -m compileall ."]
BAD = [GOOD[0], GOOD[3], GOOD[1], GOOD[2], GOOD[4]]        # 자주 바뀌는 app.py 를 먼저 복사
BASES = {"python:3.12": "sha256:1111"}
files = {"requirements.txt": {"content": "flask==3.0", "mtime": 100},
         "app.py": {"content": "print('v1')", "mtime": 100}}

cache, runs = set(), {}
first = build(GOOD, files, BASES, cache)
for line, key, status in first:
    print(f"  {key}  {status:6}  {line}")
runs["첫 빌드"] = executed(first)
runs["그대로 다시"] = executed(build(GOOD, files, BASES, cache))
files["app.py"]["mtime"] = 200                              # touch app.py
runs["mtime 만 변경"] = executed(build(GOOD, files, BASES, cache))
files["app.py"]["content"] = "print('v2')"
changed = build(GOOD, files, BASES, cache)
runs["app.py 내용 변경"] = executed(changed)
for line, key, status in changed:
    print(f"  {key}  {status:6}  {line}")

bad_cache = set()
files["app.py"]["content"] = "print('v1')"
build(BAD, files, BASES, bad_cache)
files["app.py"]["content"] = "print('v2')"
runs["순서가 나쁜 Dockerfile 에서 app.py 변경"] = executed(build(BAD, files, BASES, bad_cache))
runs["베이스 태그가 새 다이제스트로"] = executed(build(GOOD, files, {"python:3.12": "sha256:2222"}, cache))
for label, count in runs.items():
    print(f"{label:38} 실행 {count}단계")
assert list(runs.values()) == [5, 0, 0, 2, 4, 5]
assert [s for _, _, s in changed] == ["CACHED", "CACHED", "CACHED", "실행", "실행"]
assert cache_keys(GOOD, files, BASES)[2] == first[2][1]     # pip install 의 키는 app.py 와 무관하다
print("PASS 내용이 바뀐 COPY 부터 아래만 다시 실행한다: 좋은 순서 2단계, 나쁜 순서 4단계")
