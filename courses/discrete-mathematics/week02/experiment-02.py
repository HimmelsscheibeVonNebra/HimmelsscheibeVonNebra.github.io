from collections import defaultdict
buckets = defaultdict(list)
for key in range(9):
    buckets[key % 4].append(key)
print(dict(buckets), "최대 적재:", max(map(len, buckets.values())))
