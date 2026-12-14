from math import comb
vertices, size = 6, 3
print("후보", comb(vertices, size), "후보당 쌍", comb(size, 2),
      "전체 쌍 검사 상한", comb(vertices, size) * comb(size, 2))
