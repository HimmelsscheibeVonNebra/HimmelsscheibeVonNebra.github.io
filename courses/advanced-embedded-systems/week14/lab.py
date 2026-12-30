# 14주차: SDK 의 sysroot 경로와 devtool 작업 공간 — 어디에서 찾고, 파일이 어디로 옮겨 가는가
SDK = "/opt/poky/sdk"
TARGET, HOST = "cortexa57-poky-linux", "x86_64-pokysdk-linux"
TARGET_SYS = "aarch64-poky-linux"
TARGET_FILES = {"/usr/include/stdio.h", "/usr/include/zlib.h", "/usr/lib/libc.so", "/usr/lib/libz.so"}
NATIVE_FILES = {f"/usr/bin/{TARGET_SYS}/{TARGET_SYS}-gcc", "/usr/bin/cmake", "/usr/bin/pkg-config"}


def environment():
    """environment-setup-<타깃> 스크립트가 내보내는 변수 가운데 몇 개."""
    target, native = f"{SDK}/sysroots/{TARGET}", f"{SDK}/sysroots/{HOST}"
    return {"SDKTARGETSYSROOT": target, "OECORE_NATIVE_SYSROOT": native, "PATH": f"{native}/usr/bin:{native}/usr/bin/{TARGET_SYS}",
            "CC": f"{TARGET_SYS}-gcc --sysroot={target}"}


def find(kind, name, env):
    """헤더·라이브러리는 타깃 sysroot 에서, 도구는 PATH 의 네이티브 sysroot 에서 찾는다.  호스트의 /usr 는 보지 않는다."""
    if kind == "tool":
        hits = [f"{d}/{name}" for d in env["PATH"].split(":") if (d + "/" + name).removeprefix(env["OECORE_NATIVE_SYSROOT"]) in NATIVE_FILES]
        return hits[0] if hits else None
    path = {"header": "/usr/include/", "library": "/usr/lib/"}[kind] + name
    return env["SDKTARGETSYSROOT"] + path if path in TARGET_FILES else None


class Workspace:
    """devtool 이 관리하는 작업 공간 레이어 (build/workspace) 의 모형."""

    def __init__(self, layers):
        self.layers, self.files, self.kind, self.patches = layers, set(), {}, {}
    def add(self, pn, pv):                             # devtool add: 새 레시피를 작업 공간에 만든다
        self.kind[pn], self.patches[pn] = ("add", f"{pn}_{pv}.bb"), []
        self.files |= {f"workspace/recipes/{pn}/{pn}_{pv}.bb", f"workspace/appends/{pn}_{pv}.bbappend", f"workspace/sources/{pn}/"}
    def modify(self, pn):                              # devtool modify: 기존 레시피의 소스를 꺼내 git 저장소로 만든다
        recipe = next(recipes[pn] for recipes in self.layers.values() if pn in recipes)
        self.kind[pn], self.patches[pn] = ("modify", recipe), []
        self.files |= {"workspace/appends/" + recipe.replace(".bb", ".bbappend"), f"workspace/sources/{pn}/"}
    def commit(self, pn, subject):                     # 소스 트리에서 git commit
        self.patches[pn].append(f"{len(self.patches[pn]) + 1:04d}-{subject}.patch")
    def finish(self, pn, layer):                       # devtool finish: 결과를 레이어로 옮기고 작업 공간에서 뺀다
        kind, recipe = self.kind.pop(pn)
        moved = {recipe if kind == "add" else recipe.replace(".bb", ".bbappend")} | {f"{pn}/{p}" for p in self.patches.pop(pn)}
        self.layers[layer].setdefault(pn + " (devtool)", sorted(moved))
        self.files = {f for f in self.files if f"/{pn}_" not in f}
        return sorted(moved)


env = environment()
for name, value in env.items():
    print(f"{name:21} = {value}")
found = {(kind, name): find(kind, name, env) for kind, name in
         (("tool", f"{TARGET_SYS}-gcc"), ("tool", "cmake"), ("header", "zlib.h"), ("library", "libz.so"), ("header", "openssl/ssl.h"))}
for (kind, name), path in found.items():
    print(f"  {kind:8} {name:22} -> {path or '없음: 이 SDK 를 만든 이미지에 개발 패키지가 없다'}")

ws = Workspace({"meta": {"busybox": "busybox_1.36.1.bb"}, "meta-custom": {}})
ws.add("hello", "1.0")
ws.modify("busybox")
ws.commit("busybox", "fix-typo")
print("작업 공간   :", sorted(ws.files))
moved_hello, moved_busybox = ws.finish("hello", "meta-custom"), ws.finish("busybox", "meta-custom")
print("finish hello  :", moved_hello, "\nfinish busybox:", moved_busybox, "\n남은 파일     :", sorted(ws.files))

assert found[("tool", f"{TARGET_SYS}-gcc")] == "/opt/poky/sdk/sysroots/x86_64-pokysdk-linux/usr/bin/aarch64-poky-linux/aarch64-poky-linux-gcc"
assert found[("header", "zlib.h")] == "/opt/poky/sdk/sysroots/cortexa57-poky-linux/usr/include/zlib.h"
assert found[("header", "openssl/ssl.h")] is None
assert moved_hello == ["hello_1.0.bb"] and moved_busybox == ["busybox/0001-fix-typo.patch", "busybox_1.36.1.bbappend"]
assert sorted(ws.files) == ["workspace/sources/busybox/", "workspace/sources/hello/"]
print("PASS 헤더는 타깃 sysroot, 컴파일러는 네이티브 sysroot 에서 찾고, finish 는 패치와 bbappend 를 레이어로 옮긴다")
