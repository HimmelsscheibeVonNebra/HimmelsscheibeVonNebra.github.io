# 4주차 · 배열 스택, 괄호 검사, 후위 계산, 중위 -> 후위 변환
CAPACITY, TRACE = 3, "8-(3-2)"      # 스택 칸 수, 변환 과정을 출력할 중위식
PREC = {"+": 1, "-": 1, "*": 2, "/": 2}

class Stack:
    def __init__(self, cap):
        self.data, self.size = [None] * cap, 0      # size = 다음에 쓸 자리
    def push(self, x):
        if self.size == len(self.data):
            return False                            # 가득 참: 아무것도 바꾸지 않는다
        self.data[self.size], self.size = x, self.size + 1
        return True
    def pop(self):                                  # (성공 여부, 값): 값 0 과 실패를 구별한다
        if self.size == 0:
            return False, None
        self.size -= 1
        return True, self.data[self.size]
    def peek(self):
        return self.data[self.size - 1] if self.size else None

def brackets(text, pairs={")": "(", "]": "[", "}": "{"}):     # 정상이면 -1, 아니면 오류 위치
    s = Stack(len(text))
    for i, ch in enumerate(text):
        if ch in "([{":
            s.push(ch)
        elif ch in pairs and s.pop() != (True, pairs[ch]):
            return i
    return -1 if s.size == 0 else len(text)

def eval_postfix(tokens):
    s = Stack(len(tokens))
    for t in tokens:
        if t in PREC:
            right, left = s.pop()[1], s.pop()[1]    # 먼저 꺼낸 값이 오른쪽 피연산자
            s.push({"+": left + right, "-": left - right, "*": left * right, "/": left // right}[t])
        else:
            s.push(int(t))
    return s.pop()[1]

def infix_to_postfix(text, trace=False):            # 한 자리 숫자와 + - * / ( ) 만 다룬다
    s, out = Stack(len(text)), []
    for ch in text:
        if ch.isdigit():
            out.append(ch)
        elif ch == "(":
            s.push(ch)
        elif ch == ")":
            while s.peek() != "(":
                out.append(s.pop()[1])
            s.pop()
        else:                                       # 꼭대기의 우선순위가 같거나 높으면 먼저 내보낸다
            while s.size and s.peek() != "(" and PREC[s.peek()] >= PREC[ch]:
                out.append(s.pop()[1])
            s.push(ch)
        if trace:
            print(f"  읽음 {ch}   스택 {''.join(s.data[:s.size]):<4} 출력 {' '.join(out)}")
    while s.size:
        out.append(s.pop()[1])
    return out
s = Stack(CAPACITY)
pushed, popped = [s.push(x) for x in (1, 2, 3, 4)], [s.pop() for _ in range(4)]
print(f"{CAPACITY}칸 스택에 push 1,2,3,4 -> {pushed}\npop 네 번 -> {popped}")
errors = {text: brackets(text) for text in ("{[()]}", "(]", "((")}
print(f"괄호 검사 (정상 -1, 아니면 오류 위치): {errors}")
post = infix_to_postfix(TRACE, trace=True)
print(f"{TRACE} 의 후위식 {' '.join(post)} = {eval_postfix(post)}")
assert pushed == [True, True, True, False] and [v for ok, v in popped] == [3, 2, 1, None] and list(errors.values()) == [-1, 1, 2]
assert "".join(infix_to_postfix("8-3-2")) == "83-2-" and "".join(post) == "832--"
assert [eval_postfix(infix_to_postfix(e)) for e in ("8-3", "8-3-2", "8-(3-2)", "2+3*4")] == [5, 3, 7, 14]
print("PASS 스택 LIFO 3,2,1 · 괄호 오류 위치 1과 2 · 8-3-2=3, 8-(3-2)=7")
