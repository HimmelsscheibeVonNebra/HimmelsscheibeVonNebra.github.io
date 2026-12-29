# 3주차 실습: docker run 의 플래그 -> 세 구조체 -> API 호출 목록 (모형)
UNITS = {"b": 1, "k": 1024, "m": 1024 ** 2, "g": 1024 ** 3}

def parse_size(text):
    text = text.lower()
    return int(text[:-1]) * UNITS[text[-1]] if text[-1] in UNITS else int(text)

def parse_run(argv):
    config = {"Image": None, "Cmd": [], "Tty": False, "OpenStdin": False, "AttachStdout": True}
    host = {"PortBindings": {}, "Memory": 0, "AutoRemove": False}
    net = {"EndpointsConfig": {}}
    cli = {"detach": False, "name": ""}             # 구조체에 들어가지 않고 CLI 가 쓰는 값
    args = iter(argv)
    for a in args:
        if config["Image"] is not None:
            config["Cmd"].append(a)                 # 이미지 뒤는 모두 컨테이너의 명령
        elif a == "-d":
            cli["detach"] = True
        elif a == "-it":
            config["Tty"] = config["OpenStdin"] = True
        elif a == "--rm":
            host["AutoRemove"] = True
        elif a == "-p":
            host_port, container_port = next(args).split(":")
            host["PortBindings"].setdefault(container_port + "/tcp", []).append({"HostPort": host_port})
        elif a == "--memory":
            host["Memory"] = parse_size(next(args))
        elif a == "--network":
            net["EndpointsConfig"][next(args)] = {}
        elif a == "--name":
            cli["name"] = next(args)
        elif a.startswith("-"):
            raise ValueError("모형이 모르는 플래그: " + a)
        else:
            config["Image"] = a
    if cli["detach"]:
        config["AttachStdout"] = False              # -d 는 스트림에 붙지 않는다는 뜻
    return config, host, net, cli

def api_calls(config, host, image_local=True):
    calls = ["GET /_ping", "POST /containers/create"]
    if not image_local:                             # 404 를 받은 CLI 가 pull 하고 다시 create
        calls += ["POST /images/create", "POST /containers/create"]
    if config["AttachStdout"]:
        calls.append("POST /containers/{id}/attach")
    condition = "removed" if host["AutoRemove"] else "next-exit"
    calls += [f"POST /containers/{{id}}/wait?condition={condition}", "POST /containers/{id}/start"]
    if config["AttachStdout"] and config["Tty"]:
        calls.append("POST /containers/{id}/resize")
    return calls

config, host, net, cli = parse_run(["-d", "-p", "8080:80", "--memory", "64m", "--name", "web", "nginx"])
print("Config          :", config)
print("HostConfig      :", host)
print("NetworkingConfig:", net)
assert config["Image"] == "nginx" and config["AttachStdout"] is False
assert host["PortBindings"] == {"80/tcp": [{"HostPort": "8080"}]} and host["Memory"] == 67108864

CASES = [("-d, 이미지 있음", ["-d", "nginx"], True), ("-d, 이미지 없음", ["-d", "nginx"], False),
         ("-it --rm", ["-it", "--rm", "busybox", "sh"], True), ("플래그 없음", ["nginx"], True)]
counts = {}
for label, argv, local in CASES:
    c, h, _, _ = parse_run(argv)
    calls = api_calls(c, h, local)
    counts[label] = len(calls)
    print(f"{label:14} {len(calls)}개: " + " | ".join(calls))
assert counts == {"-d, 이미지 있음": 4, "-d, 이미지 없음": 6, "-it --rm": 6, "플래그 없음": 5}
c, h, _, _ = parse_run(["-it", "--rm", "busybox", "sh"])
assert c["Cmd"] == ["sh"] and api_calls(c, h).index("POST /containers/{id}/attach") < api_calls(c, h).index("POST /containers/{id}/start")
print("PASS -p 8080:80 은 HostConfig.PortBindings, 64m 은 67108864, attach 는 start 보다 먼저")
