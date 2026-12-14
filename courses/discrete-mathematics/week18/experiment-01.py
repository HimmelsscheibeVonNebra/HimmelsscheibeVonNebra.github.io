left,right=[1,1,1],[1,1]
degree=2
pairs=[(i,j) for i in range(len(left)) for j in range(len(right)) if i+j==degree]
print(pairs, "계수", sum(left[i]*right[j] for i,j in pairs))
