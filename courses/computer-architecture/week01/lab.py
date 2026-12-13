def time_ns(instructions, cpi, frequency_ghz):
    return instructions * cpi / frequency_ghz

assert time_ns(100, 2, 2) == 100
assert time_ns(100, 1.5, 1) == 150
assert time_ns(60, 1.5, 1) == 90
print("PASS CPI와 클록에 따른 CPU 시간")
