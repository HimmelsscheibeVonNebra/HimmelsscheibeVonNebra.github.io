for values in ([3, 2, 1], [2, 1, 3]):
    partial = sorted(values[:-1]) + values[-1:]
    print(values, "접두부", partial[:-1], "전체 성공", partial == sorted(values))
