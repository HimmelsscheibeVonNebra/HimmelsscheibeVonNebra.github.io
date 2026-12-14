a,b=[1,1,1],[1,0,1]
result=[0]*(len(a)+len(b)-1)
for i,x in enumerate(a):
    for j,y in enumerate(b):
        result[i+j]+=x*y
assert result==[1,1,2,1,1]
print(result)
