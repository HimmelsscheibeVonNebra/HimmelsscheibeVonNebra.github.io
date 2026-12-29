# 4주차 실습: 라우터 - 미들웨어 - 백엔드 3단 구조의 모형
import re

API_MIN, API_MAX = "1.40", "1.50"      # 모형 값. 실제 범위는 docker version 으로 확인한다.

def ver(text):
    return tuple(int(part) for part in text.split("."))

class FakeDaemon:                        # 라우터가 요구하는 Backend 인터페이스의 구현
    def __init__(self):
        self.containers = []

    def container_create(self, name):
        self.containers.append(name)
        return {"Id": f"id-{len(self.containers)}"}

    def container_list(self):
        return list(self.containers)

def pattern_of(path):                    # "/containers/{id}/start" -> 버전 접두사를 허용하는 정규식
    body = re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", path)
    return re.compile(r"^(?:/v(?P<version>[0-9.]+))?" + body + "$")

def version_middleware(handler, trace):
    def wrapped(version, params, body):
        trace.append("version 미들웨어")
        version = version or API_MAX     # 접두사가 없으면 서버의 기본 버전
        if ver(version) > ver(API_MAX) or ver(version) < ver(API_MIN):
            return 400, f"지원하지 않는 API 버전 {version}"
        return handler(version, params, body)
    return wrapped

class Server:
    def __init__(self, backend):
        self.routes, self.trace = [], []
        self.add("GET", "/_ping", "ping", lambda v, p, b: (200, "OK"))
        self.add("POST", "/containers/create", "postContainersCreate",
                 lambda v, p, b: (201, backend.container_create(b)))
        self.add("GET", "/containers/json", "컨테이너 목록", lambda v, p, b: (200, backend.container_list()))
        self.add("POST", "/containers/{id}/start", "postContainersStart", lambda v, p, b: (204, p["id"]))

    def add(self, method, path, name, handler):
        self.routes.append((method, pattern_of(path), name, version_middleware(handler, self.trace)))
    def serve(self, method, url, body=None):
        self.trace.clear()
        for route_method, pattern, name, handler in self.routes:
            match = pattern.match(url)
            if match and method == route_method:
                params = match.groupdict()
                self.trace.append("라우터: " + name)
                status, result = handler(params.pop("version"), params, body)
                return status, name, result
        return 404, None, "page not found"
server = Server(FakeDaemon())
REQUESTS = [("POST", "/containers/create", "web"), ("POST", "/v1.45/containers/id-1/start", None),
            ("GET", "/v1.40/containers/json", None), ("GET", "/containers/json", None),
            ("GET", "/v1.9/containers/json", None), ("GET", "/v1.99/_ping", None), ("GET", "/hello", None)]
results = {}
for method, url, body in REQUESTS:
    results[url] = server.serve(method, url, body)
    print(f"{method:4} {url:30} -> {results[url]}  [{' > '.join(server.trace)}]")
assert results["/v1.40/containers/json"] == results["/containers/json"] == (200, "컨테이너 목록", ["web"])
assert results["/v1.45/containers/id-1/start"] == (204, "postContainersStart", "id-1")
assert "1.9" > "1.40" and ver("1.9") < ver("1.40")       # 문자열 비교와 숫자 비교는 결과가 다르다
assert results["/v1.9/containers/json"][0] == 400 and results["/v1.99/_ping"][0] == 400
assert results["/hello"][0] == 404
server.add("GET", "/hello", "hello", lambda v, p, b: (200, "hello from dockerd 모형"))
print("라우트 추가 뒤 GET /hello ->", server.serve("GET", "/hello"))
assert server.serve("GET", "/hello")[0] == 200
print("PASS 버전 접두사가 있든 없든 같은 핸들러, 범위 밖 버전은 400, 없는 경로는 404")
