from itertools import product
for p,q in product((False,True), repeat=2):
    original = not p or q
    contrapositive = q or not p
    assert original == contrapositive
    print(p,q,original, "역", not q or p)
