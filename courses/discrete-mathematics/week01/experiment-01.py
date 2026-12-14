domain = [0, 1]
answers = (
    all(any(x == y for y in domain) for x in domain),
    any(all(x == y for x in domain) for y in domain),
)
print("∀x∃y, ∃y∀x:", answers)
