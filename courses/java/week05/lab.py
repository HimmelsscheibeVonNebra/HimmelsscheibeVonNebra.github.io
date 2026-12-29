# 5주차 모형: 힙의 객체와 참조(별칭, null), 캡슐화된 BankAccount, 도달 가능성으로 보는 GC
# 힙은 주소 -> 객체 dict 다. 실제 JVM 의 가비지 컬렉터는 훨씬 정교하지만 "루트에서 닿는가"라는 기준은 같다.
heap, roots = {}, {}          # roots: main 의 지역 변수 (스택)

def new(cls, **fields):
    ref = f"@{len(heap) + 1}"
    heap[ref] = {"class": cls, **fields}
    return ref

def deposit(ref, amount):
    if ref is None:
        raise RuntimeError("NullPointerException")
    if amount <= 0:
        raise ValueError("입금액은 양수")
    heap[ref]["balance"] += amount

def withdraw(ref, amount):
    if ref is None:
        raise RuntimeError("NullPointerException")
    if amount <= 0 or amount > heap[ref]["balance"]:      # 불변식: 잔액은 음수가 될 수 없다
        raise ValueError("잔액 부족")
    heap[ref]["balance"] -= amount

def mark_sweep():
    marked, todo = set(), [r for r in roots.values() if r]
    while todo:                                   # mark: 루트에서 참조를 따라간다
        ref = todo.pop()
        if ref not in marked:
            marked.add(ref)
            todo += [v for v in heap[ref].values() if isinstance(v, str) and v in heap]
    dead = sorted(set(heap) - marked)
    for ref in dead:                              # sweep: 표시되지 않은 객체를 치운다
        del heap[ref]
    return dead

def show(title):
    print(f"-- {title}")
    print("   스택:", roots)
    for ref, obj in heap.items():
        print(f"   {ref} {obj}")

roots["a"] = new("BankAccount", owner="kim", balance=1000)
roots["b"] = roots["a"]                           # BankAccount b = a;  객체가 아니라 참조를 복사
deposit(roots["b"], 500)
withdraw(roots["a"], 300)
show("b.deposit(500); a.withdraw(300)")
assert roots["a"] == roots["b"] and heap[roots["a"]]["balance"] == 1200
try:
    withdraw(roots["a"], 5000)
except ValueError as e:
    print("   withdraw(5000) 거부:", e, "/ 잔액", heap[roots["a"]]["balance"])
assert heap[roots["a"]]["balance"] == 1200

roots["c"] = new("BankAccount", owner="lee", balance=50)
p, q = new("Node", next=None), new("Node", next=None)
heap[p]["next"], heap[q]["next"] = q, p           # 서로를 가리키는 두 객체
roots["shelf"] = new("Book[]", e0=new("Book", title="자바"), e1=None)
roots["c"] = None                                 # c = null;
show("c = null; 서로 가리키는 Node 둘은 변수가 없다")
try:
    deposit(roots["c"], 10)
except RuntimeError as e:
    print("   c.deposit(10) ->", e)
before = len(heap)
dead = mark_sweep()
show(f"GC 뒤: {dead} 회수")
assert dead == ["@2", "@3", "@4"] and len(heap) == before - 3
print(f"PASS 별칭으로 잔액 1200, 객체 {before}개 중 도달 불가 3개 회수(순환 참조 포함)")
