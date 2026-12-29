# 9주차 실습(중간 점검): 플래그 -> 옵션 함수 -> OCI 스펙(config.json 꼴 dict) -> 검증 (모형)
import json

NS_TYPES = {"pid", "network", "mount", "ipc", "uts", "user", "cgroup", "time"}
def default_spec():
    return {"ociVersion": "1.2.0", "root": {"path": "rootfs"},
            "process": {"args": [], "cwd": "/", "env": ["PATH=/usr/sbin:/usr/bin:/sbin:/bin"]},
            "mounts": [{"destination": "/proc", "type": "proc", "source": "proc"}],
            "linux": {"namespaces": [{"type": t} for t in ("pid", "network", "mount", "ipc", "uts")],
                      "resources": {}}}
def with_common(flags):
    return lambda s: s["process"].update(args=list(flags["cmd"]))
def with_resources(flags):
    return lambda s: s["linux"]["resources"].update(
        {"memory": {"limit": flags["memory"]}} if "memory" in flags else {})
def with_namespaces(flags):
    def apply(s):
        mode = flags.get("network", "bridge")
        others = [n for n in s["linux"]["namespaces"] if n["type"] != "network"]
        if mode == "host":
            s["linux"]["namespaces"] = others                      # 항목 없음: 호스트의 것을 쓴다
        elif mode.startswith("container:"):
            path = f"/proc/{mode.split(':')[1]}/ns/net"            # 기존 namespace 에 들어간다
            s["linux"]["namespaces"] = others + [{"type": "network", "path": path}]
    return apply
def with_mounts(flags):
    return lambda s: s["mounts"].extend(
        {"destination": dst, "type": "bind", "source": src} for src, dst in flags.get("volumes", []))

def create_spec(flags):
    spec = default_spec()
    for option in (with_common(flags), with_resources(flags), with_namespaces(flags), with_mounts(flags)):
        option(spec)                       # 옵션 하나는 스펙의 일부 필드만 고친다
    return spec
def validate(spec):
    errors, linux = [], spec.get("linux", {})
    if not spec.get("process", {}).get("args"):
        errors.append("process.args 가 비어 있다")
    if not spec.get("process", {}).get("cwd", "").startswith("/"):
        errors.append("process.cwd 는 절대 경로여야 한다")
    types = [n.get("type") for n in linux.get("namespaces", [])]
    errors += [f"모르는 namespace 종류 {t}" for t in types if t not in NS_TYPES]
    errors += [f"namespace {t} 가 두 번 나온다" for t in sorted(set(types)) if types.count(t) > 1]
    errors += [f"마운트 대상이 절대 경로가 아니다: {m['destination']}"
               for m in spec.get("mounts", []) if not m["destination"].startswith("/")]
    limit = linux.get("resources", {}).get("memory", {}).get("limit")
    if limit is not None and (not isinstance(limit, int) or limit <= 0):
        errors.append("memory.limit 는 양의 정수여야 한다 (모형의 규칙)")
    return errors

RUN = {"cmd": ["nginx", "-g", "daemon off;"], "memory": 64 * 1024 ** 2, "publish": "8080:80",
       "restart": "on-failure:3", "volumes": [("/srv/www", "/usr/share/nginx/html")]}
spec = create_spec(RUN)
print(json.dumps(spec["linux"], ensure_ascii=False))
print("마운트 대상:", [m["destination"] for m in spec["mounts"]], "· 오류:", validate(spec))
assert validate(spec) == [] and spec["linux"]["resources"]["memory"]["limit"] == 67108864
assert "8080" not in json.dumps(spec) and "on-failure" not in json.dumps(spec)        # -p 와 --restart 는 스펙에 없다
for mode in ("bridge", "host", "container:1234", "none"):
    namespaces = create_spec({**RUN, "network": mode})["linux"]["namespaces"]
    entry = [n for n in namespaces if n["type"] == "network"]
    print(f"--network {mode:15} namespace {len(namespaces)}개, network 항목: {entry}")
assert len(create_spec({**RUN, "network": "host"})["linux"]["namespaces"]) == 4
assert create_spec({**RUN, "network": "container:1234"})["linux"]["namespaces"][-1]["path"] == "/proc/1234/ns/net"
broken = create_spec({"cmd": [], "memory": 0, "volumes": [("/srv", "data")]})
broken["process"]["cwd"] = "app"
broken["linux"]["namespaces"] += [{"type": "pid"}, {"type": "disk"}]
problems = validate(broken)
print("\n".join("  오류: " + problem for problem in problems))
assert len(problems) == 6
print("PASS 64m -> 67108864, 포트·재시작 정책은 스펙에 없고, 고장 난 스펙에서 오류 6건을 찾는다")
