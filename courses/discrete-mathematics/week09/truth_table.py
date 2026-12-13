from itertools import product


def implies(p, q):
    return not p or q


def main():
    print("P Q | P→Q ¬Q→¬P Q→P")
    for p, q in product((False, True), repeat=2):
        implication = implies(p, q)
        contrapositive = implies(not q, not p)
        converse = implies(q, p)
        print(f"{int(p)} {int(q)} |  {int(implication)}     {int(contrapositive)}     {int(converse)}")


if __name__ == "__main__":
    main()
