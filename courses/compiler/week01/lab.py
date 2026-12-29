# 1주차 · return 2 + 3; 이 종료 상태 5가 되기까지 (다섯 단계의 축소 모형)
import re

SOURCES = ["int main(void) { return 2 + 3; }",
           "int main(void) { return 2 - 3; }",
           "int main(void) { return 300; }"]


def tokens(source):                     # 글자 -> 토큰
    return re.findall(r"[A-Za-z_]\w*|\d+|[(){};+\-]", source)


def tree(words):                        # 토큰 -> 트리 (+, - 만 있는 식을 왼쪽부터 묶는다)
    begin = words.index("return") + 1
    items = words[begin:words.index(";", begin)]
    node = ("num", int(items[0]))
    for k in range(1, len(items), 2):
        node = ("binary", items[k], node, ("num", int(items[k + 1])))
    return node


def lower(node, code):                  # 트리 -> 명령열 (자식 먼저, 연산은 나중)
    if node[0] == "num":
        code.append(("const", node[1]))
    else:
        lower(node[2], code)
        lower(node[3], code)
        code.append(("add",) if node[1] == "+" else ("sub",))
    return code


def run(code):                          # 명령열 -> 값 (임시 값은 스택에 쌓는다)
    stack = []
    for ins in code:
        if ins[0] == "const":
            stack.append(ins[1])
        else:
            right, left = stack.pop(), stack.pop()
            stack.append(left + right if ins[0] == "add" else left - right)
        print(f"    {' '.join(map(str, ins)):<10} 스택 {stack}")
    return stack.pop()


results = []
for source in SOURCES:
    words = tokens(source)
    ast = tree(words)
    code = lower(ast, []) + [("ret",)]
    print(f"원문  {source}")
    print(f"  토큰 {len(words)}개: {' '.join(words)}")
    print(f"  트리 {ast}")
    value = run(code[:-1])
    status = value % 256                # 셸이 보는 종료 상태는 아래 8비트뿐이다
    print(f"  반환값 {value} -> 종료 상태 {status} (화면에 인쇄한 글자는 없다)")
    results.append((len(words), value, status))

assert results[0] == (12, 5, 5)
assert results[1] == (12, -1, 255)
assert results[2] == (10, 300, 44)
print("PASS return 2 + 3 은 토큰 12개, 명령 const 2·const 3·add·ret 을 거쳐 종료 상태 5")
