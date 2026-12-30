"""All patterns of a run up to eight ordinary gates, all prior prefixes."""
import itertools
total=0
for m in range(9):
    for gates in itertools.product(range(4),repeat=m):
        # 0=constant 0, 1=constant 1, 2=y, 3=1+y
        frozen=[j for j in range(1,m) if gates[j-1]==2]
        options={}
        for last,first,right in itertools.product(range(-1,m+1),range(2),range(2)):
            z=[first]
            for j,g in enumerate(gates,1):
                b=(last>=j+1) if j<m else right
                z.append(z[-1] & [0,1,int(b),1-int(b)][g])
            assert z==sorted(z,reverse=True)
            assert all(z[j]<=(last>=j) for j in frozen)
            options.setdefault(tuple(z[j] for j in frozen),set()).add(tuple(z))
            total+=1
        assert max(map(len,options.values()))<=min(m+2,4)
print('diagonal compression transitions checked:',total)
