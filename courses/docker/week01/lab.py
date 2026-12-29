# 1주차 실습: 다섯 실행 파일의 통신 지도와 프로세스 트리 (모형)
LINKS = [  # (요청하는 쪽, 받는 쪽, 경계를 넘는 방식)
    ("docker", "dockerd", "HTTP (Unix 소켓)"),
    ("dockerd", "containerd", "gRPC"),
    ("containerd", "containerd-shim-runc-v2", "ttrpc"),
    ("containerd-shim-runc-v2", "runc", "fork/exec"),
    ("runc", "nginx", "execve"),
]
REPOS = {  # 로컬 디렉터리 -> (저장소, 태그)
    "cli": ("docker/cli", "v29.10.0"),
    "moby": ("moby/moby", "docker-v29.10.0"),
    "containerd": ("containerd/containerd", "v2.4.2"),
    "runc": ("opencontainers/runc", "v1.5.3"),
    "buildkit": ("moby/buildkit", "v0.35.0"),
}
ENTRY = {  # 실행 파일 -> 진입점 파일
    "docker": "cli/cmd/docker/docker.go",
    "dockerd": "moby/cmd/dockerd/main.go",
    "containerd": "containerd/cmd/containerd/main.go",
    "containerd-shim-runc-v2": "containerd/cmd/containerd-shim-runc-v2/main.go",
    "runc": "runc/main.go",
}
# 컨테이너가 실행 중일 때 살아 있는 프로세스: 자식 -> 부모 (데몬은 init 이 관리한다고 가정)
PARENT = {"dockerd": "init", "containerd": "init",
          "containerd-shim-runc-v2": "init", "nginx": "containerd-shim-runc-v2"}

def route(src, dst):
    """src 에서 dst 까지 요청이 넘어가는 경계를 순서대로 돌려준다."""
    hops, cur = [], src
    while cur != dst:
        link = next(l for l in LINKS if l[0] == cur)
        hops.append(link)
        cur = link[1]
    return hops

def repo_of(path):
    return REPOS[path.split("/")[0]]

def ancestors(proc):
    chain = []
    while proc in PARENT:
        proc = PARENT[proc]
        chain.append(proc)
    return chain

hops = route("docker", "nginx")
print("요청이 내려가는 길")
for i, (a, b, how) in enumerate(hops, 1):
    print(f"  {i}. {a:24} -> {b:24} {how}")
print("실행 파일과 저장소")
for exe, path in ENTRY.items():
    repo, tag = repo_of(path)
    print(f"  {exe:24} {repo:22} {tag:16} {path}")
repos_used = {repo_of(p)[0] for p in ENTRY.values()}
print("실행 파일 5개가 나오는 저장소 수:", len(repos_used))
print("실행 중 살아 있는 프로세스:", ", ".join(PARENT))
print("nginx 의 조상:", " <- ".join(ancestors("nginx")))

assert len(hops) == 5 and [h[2] for h in hops][1:3] == ["gRPC", "ttrpc"]
assert repo_of(ENTRY["docker"]) != repo_of(ENTRY["dockerd"])          # CLI 와 데몬은 다른 저장소
assert repo_of(ENTRY["containerd"]) == repo_of(ENTRY["containerd-shim-runc-v2"])
assert len(repos_used) == 4
assert "runc" not in PARENT                                           # runc 는 일을 마치면 사라진다
assert "dockerd" not in ancestors("nginx") and "containerd" not in ancestors("nginx")
print("PASS 경계 5개(HTTP, gRPC, ttrpc, fork/exec, execve), 저장소 4개, nginx 의 부모는 shim")
