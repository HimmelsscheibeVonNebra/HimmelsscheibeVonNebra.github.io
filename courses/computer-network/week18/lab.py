def late_packets(arrivals, start, interval):
    return sum(arrival > start + number * interval
               for number, arrival in enumerate(arrivals))

assert late_packets([5, 34, 46], 5, 20) == 2
assert late_packets([5, 34, 46], 15, 20) == 0
print("PASS 재생 버퍼 크기별 마감 위반 수")
