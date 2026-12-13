def multiply(left, right):
    coefficients = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            coefficients[i + j] += a * b
    return coefficients

assert multiply([1, 1, 1], [1, 1]) == [1, 2, 2, 1]
assert multiply([1, 1, 1], [1, 0, 1]) == [1, 1, 2, 1, 1]
print("PASS 생성함수 곱의 계수")
