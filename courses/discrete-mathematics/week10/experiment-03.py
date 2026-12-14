activities = [(0,10),(1,2),(2,3)]
earliest_start = min(activities)
compatible = [(a,b) for a in activities for b in activities if a[1] <= b[0]]
print("가장 빠른 시작", earliest_start, "활동 두 개가 가능한 쌍", compatible)
