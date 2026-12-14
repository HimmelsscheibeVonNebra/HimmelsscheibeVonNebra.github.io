from itertools import permutations
edges = [("A","B"),("A","C"),("B","D"),("C","D")]
orders = [order for order in permutations("ABCD")
          if all(order.index(u)<order.index(v) for u,v in edges)]
print(orders)
