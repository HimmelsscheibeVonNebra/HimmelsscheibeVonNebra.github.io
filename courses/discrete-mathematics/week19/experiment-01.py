edges={(0,1),(1,2),(2,3)}
for subset in ({0,2},{1,2}):
    bad=[edge for edge in sorted(edges) if set(edge)<=subset]
    print(subset,"독립",not bad,"위반",bad)
