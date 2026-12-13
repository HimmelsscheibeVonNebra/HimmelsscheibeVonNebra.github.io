def choose_path(direct, first_hop, second_hop):
    return min((direct, "A-D"), (first_hop + second_hop, "A-B-D"))

assert choose_path(8, 2, 3) == (5, "A-B-D")
assert choose_path(8, 2, 9) == (8, "A-D")
deliveries = [{("A", "B"), ("B", "C")}, {("A", "B"), ("B", "D")}]
assert len(set.union(*deliveries)) == 3
print("PASS 최소 비용 경로와 공유 링크 복제")
