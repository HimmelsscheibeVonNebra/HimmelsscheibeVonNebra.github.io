from math import isclose

def bit_rate(levels, symbols_per_second):
    return (levels.bit_length() - 1) * symbols_per_second

assert bit_rate(4, 1000) == 2000
assert bit_rate(8, 1000) == 3000
assert isclose(800 / bit_rate(4, 1000) + 200_000 / 200_000_000, .401)
print("PASS 4레벨·8레벨 전송률과 직렬화·전파 지연")
