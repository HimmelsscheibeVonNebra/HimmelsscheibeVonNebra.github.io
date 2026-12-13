def completion_time(links, packets, slot_time):
    return (links + packets - 1) * slot_time

assert 3 * 8 * 1000 == 24000
assert completion_time(2, 2, 1) == 3
assert completion_time(3, 4, 1) == 6
print("PASS TDM 전송률과 저장 후 전달 시간")
