paths = {"A-D":(1,9), "A-B-D":(2,4)}
print("간선 수 기준", min(paths,key=lambda p:paths[p][0]))
print("비용 기준", min(paths,key=lambda p:paths[p][1]))
