from collections import Counter
data = [3, 1, 2, 1]
original = data.copy()
for end in range(1, len(data)):
    value = data[end]
    i = end
    while i and data[i-1] > value:
        data[i] = data[i-1]
        i -= 1
    data[i] = value
    prefix = data[:end+1]
    assert prefix == sorted(prefix)
    assert Counter(prefix) == Counter(original[:end+1])
    print(end, prefix)
