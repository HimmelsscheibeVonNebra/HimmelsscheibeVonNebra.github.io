# 8주차 실습: overlay 합성 뷰, copy-up, whiteout (모형)
WHITEOUT = "<whiteout>"                    # 실제 overlayfs 는 문자 장치 파일로 삭제를 표시한다

class Overlay:
    def __init__(self, lowers):
        self.lowers = lowers               # 읽기 전용 층, 아래에서 위 순서
        self.upper, self.copied_up = {}, 0  # 컨테이너마다 따로 갖는 쓰기 층

    def lower(self, path):
        for layer in reversed(self.lowers):
            if path in layer:
                return None if layer[path] == WHITEOUT else layer[path]
        return None

    def read(self, path):
        if path in self.upper:
            return None if self.upper[path] == WHITEOUT else self.upper[path]
        return self.lower(path)
    def create(self, path, data):
        self.upper[path] = data
    def modify(self, path, index, char):   # 파일의 한 글자만 고친다
        if self.read(path) is None:
            raise FileNotFoundError(path)
        if path not in self.upper:         # copy-up: 아래 층의 파일 전체를 먼저 upper 로 복사한다
            self.upper[path] = self.lower(path)
            self.copied_up += len(self.upper[path])
        data = self.upper[path]
        self.upper[path] = data[:index] + char + data[index + 1:]

    def delete(self, path):
        if self.read(path) is None:
            raise FileNotFoundError(path)
        if self.lower(path) is not None:
            self.upper[path] = WHITEOUT    # 아래 층은 못 지우므로 가림 표시를 남긴다
        else:
            del self.upper[path]
    def listing(self):
        paths = set(self.upper).union(*self.lowers)
        return sorted(p for p in paths if self.read(p) is not None)
    def diff(self):                        # docker diff: A 추가, C 변경, D 삭제
        kind = lambda p, v: "D" if v == WHITEOUT else "C" if self.lower(p) is not None else "A"
        return sorted((kind(p, v), p) for p, v in self.upper.items())

LAYER1 = {"/bin/sh": "sh", "/etc/os-release": "base", "/tmp/build.log": "log", "/var/big.dat": "x" * 1000}
LAYER2 = {"/usr/sbin/nginx": "nginx", "/etc/nginx.conf": "listen 80", "/tmp/build.log": WHITEOUT}
c1, c2 = Overlay([LAYER1, LAYER2]), Overlay([LAYER1, LAYER2])   # 같은 이미지, 다른 쓰기 층
print("이미지 뷰:", c1.listing())
assert c1.read("/tmp/build.log") is None and len(c1.listing()) == 5

c1.modify("/var/big.dat", 0, "Y")
c1.create("/var/log/access.log", "GET /")
c1.delete("/etc/nginx.conf")
for kind, path in c1.diff():
    print(f"  {kind} {path}")
upper_bytes = sum(len(v) for v in c1.upper.values() if v != WHITEOUT)
print("c1: copy-up", c1.copied_up, "바이트, upper", upper_bytes, "바이트")
print("c2 가 보는 big.dat 첫 글자:", c2.read("/var/big.dat")[0], "· nginx.conf:", c2.read("/etc/nginx.conf"))
assert c1.diff() == [("A", "/var/log/access.log"), ("C", "/var/big.dat"), ("D", "/etc/nginx.conf")]
assert (c1.copied_up, upper_bytes) == (1000, 1005)
assert c2.upper == {} and c2.read("/var/big.dat") == "x" * 1000      # 아래 층은 그대로다
assert LAYER1["/var/big.dat"][0] == "x" and LAYER2["/etc/nginx.conf"] == "listen 80"
c1.create("/data/db.txt", "rows")          # 볼륨이라면 이 쓰기는 upper 가 아니라 볼륨으로 간다
VOLUME_PATHS = ("/data/",)
layer3 = {p: v for p, v in c1.upper.items() if not p.startswith(VOLUME_PATHS)}   # docker commit
c3 = Overlay([LAYER1, LAYER2, layer3])
print("commit 한 층:", sorted(layer3))
print("새 이미지 뷰:", c3.listing())
assert "/data/db.txt" not in c3.listing() and c3.read("/etc/nginx.conf") is None
assert c3.read("/var/big.dat")[0] == "Y" and len(c3.listing()) == 5
print("PASS 1글자 수정에 1000바이트 copy-up, 삭제는 whiteout, 두 컨테이너는 아래 층을 공유한다")
