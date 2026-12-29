# 1주차 · URL 분해와 상대 주소 해석 — 브라우저의 new URL(링크, 기준 주소) 가 하는 일의 모형
DEFAULT_PORT = {"http": 80, "https": 443}
BASE = "https://shop.example.com/shows/list.html?page=2#top"      # 지금 보고 있는 문서의 주소
LINKS = ["detail.html?id=7", "../img/logo.png", "/about", "?page=3", "#seat",
         "//cdn.example.com/app.js", "http://shop.example.com/shows/", "https://shop.example.com:8443/admin"]

def split_ref(ref):                                   # 경로 ? 쿼리 # 프래그먼트
    ref, _, fragment = ref.partition("#")
    path, _, query = ref.partition("?")
    return path, query, fragment

def parse(url):                                       # 절대 주소를 여섯 부분으로 나눈다
    scheme, rest = url.split("://", 1)
    rest, query, fragment = split_ref(rest)
    authority, _, path = rest.partition("/")
    host, _, port = authority.partition(":")
    return {"scheme": scheme, "host": host, "port": int(port) if port else DEFAULT_PORT[scheme],
            "path": "/" + path, "query": query, "fragment": fragment}

def remove_dots(path):                                # "." 은 버리고 ".." 은 한 단계 위로
    out, segments = [], path.split("/")[1:]
    for k, seg in enumerate(segments):
        if seg == "..":
            if out:
                out.pop()
        elif seg != ".":
            out.append(seg)
        if seg in (".", "..") and k == len(segments) - 1:
            out.append("")
    return "/" + "/".join(out)

def resolve(base, ref):                               # 상대 주소를 기준 주소에 대어 절대 주소로 만든다
    if "://" in ref:
        return parse(ref)
    b = parse(base)
    if ref.startswith("//"):                          # 스킴만 물려받는다
        return parse(b["scheme"] + ":" + ref)
    path, query, fragment = split_ref(ref)
    if path.startswith("/"):                          # 호스트의 루트부터
        new_path = remove_dots(path)
    elif path:                                        # 기준 문서가 든 폴더부터
        new_path = remove_dots(b["path"].rsplit("/", 1)[0] + "/" + path)
    else:                                             # 경로가 없으면 같은 문서
        new_path = b["path"]
        if "?" not in ref:
            query = b["query"]
    return {**b, "path": new_path, "query": query, "fragment": fragment}

def unparse(u):
    port = "" if u["port"] == DEFAULT_PORT[u["scheme"]] else f":{u['port']}"
    return (f"{u['scheme']}://{u['host']}{port}{u['path']}" + ("?" + u["query"] if u["query"] else "")
            + ("#" + u["fragment"] if u["fragment"] else ""))

def origin(u):                                        # 출처 = (스킴, 호스트, 포트)
    return (u["scheme"], u["host"], u["port"])

base = parse(BASE)
print("기준 주소:", BASE)
for key, value in base.items():
    print(f"  {key:<8} = {value!r}")
print("쿼리 해석:", dict(pair.split("=") for pair in base["query"].split("&")))
print(f"\n{'링크':<36} {'절대 주소':<52} 같은 출처")
results = {}
for link in LINKS:
    u = resolve(BASE, link)
    results[link] = unparse(u)
    print(f"{link:<36} {unparse(u):<52} {'예' if origin(u) == origin(base) else '아니오'}")

assert base["port"] == 443 and base["path"] == "/shows/list.html" and base["fragment"] == "top"
assert results["detail.html?id=7"] == "https://shop.example.com/shows/detail.html?id=7"
assert results["../img/logo.png"] == "https://shop.example.com/img/logo.png"
assert results["?page=3"] == "https://shop.example.com/shows/list.html?page=3"
assert results["#seat"] == "https://shop.example.com/shows/list.html?page=2#seat"
same = [link for link in LINKS if origin(resolve(BASE, link)) == origin(base)]
assert len(same) == 5
print(f"PASS 링크 {len(LINKS)}개를 절대 주소로 해석했고 그중 {len(same)}개가 기준 문서와 같은 출처")
