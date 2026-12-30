"""Finite checks: all single-bit strategies on small ports, triangular broadcast,
and hierarchical selection with unequal miniature block sizes."""
from itertools import product
def triangular(k):
    # explicit bit-level implementation, with pointer, flag, stage and guard
    rows=[[(i,j) for j in range(i+1,k)] for i in range(k)]
    pairs=sum(rows,[])
    p=[0]*k; x={ij:0 for ij in pairs}; i=0; phase=0; tmp=0
    num=0
    seen=set()
    while True:
        key=(tuple(p),tuple(x.values()),i,phase,tmp)
        assert key not in seen
        seen.add(key)
        z=[sum((x[u,v]^p[v])<<(v-u-1) for u,v in row) for row in rows]
        if phase==0:
            assert num==sum(z[j]<<(len(pairs)-sum(len(row) for row in rows[:j+1])) for j in range(k))
            if all(z[j]==(1<<len(row))-1 for j,row in enumerate(rows)):break
            need=max(j for j,row in enumerate(rows) if z[j]<(1<<len(row))-1)
            if need!=i:
                i^=(need^i)&-(need^i);continue
            phase=1; continue
        elif phase==1:
            action=next((j for j in range(i+1,k) if p[j]!=((z[i]+1)>>(j-i-1)&1)),None)
            if action is None:phase=2;tmp=p[i];continue
        elif phase==2:
            if p[i]!=tmp:phase=3;continue
            action=i
        else:
            action=next((j for j in range(i+1,k) if p[j]),None)
            if action is None:action=next((j for j in range(i+1,k) if z[j]),None)
            if action is None:phase=0;num+=1;continue
        p[action]^=1
        for u,v in pairs:
            if v==action:x[u,v]^=1
            if u==action:x[u,v]=0
    assert num+1==2**len(pairs)
    print('broadcast symbols',k,'data words',num+1,'total initial states',len(seen))
def hierarchy():
    # nested mixed-radix coordinates, layer 0 through h-1 from bottom
    s=[1,2,1];k=[2**(2**r-1) for r in s];b=6
    leaves=list(product(*[range(t) for t in k]));h=len(k)
    allbits=[(leaf,c) for leaf in leaves for c in range(b)]
    data=dict.fromkeys(allbits,0)
    def block(leaf,j):return leaf[j:]
    groups=[];free=allbits.copy()
    for j in range(h):
        groups.append({})
        for leaf in leaves:
            g=block(leaf,j)
            if g in groups[j]:continue
            reg=[u for u in free if block(u[0],j)==g][:s[j]+1]
            assert len(reg)==s[j]+1
            groups[j][g]=reg
            for x in reg:free.remove(x)
    def val(j,g):
        a,*rest=groups[j][g]
        addr=sum(data[x]<<i for i,x in enumerate(rest))
        return (g[0]>>(addr-1)&1) if addr else data[a]
    def chosen(leaf,j):
        return all(val(i,block(leaf,i)) for i in range(j))
    def clear(j):
        for i in range(j):
            for r in groups[i].values():data[r[0]]=0
    def select(j,leaf):
        if j==0:return
        t=j-1
        for r in groups[t].values():data[r[0]]=1
        addr=0
        for to in list(range(1,2**s[t]))+[0]:
            for a in range(s[t]):
                if (to^addr)>>a&1:
                    ref=list(groups[t].values())[0][a+1]
                    select(t,ref[0])
                    for r in groups[t].values():
                        for bit in r[1:]:
                            if bit[1]==ref[1] and chosen(bit[0],t):data[bit]^=1
                    clear(t)
            addr=to
            if to:
                target=(leaf[t]>>(to-1))&1
                for g,r in groups[t].items():data[r[0]]&=int(val(t,g)==target)
        select(t,leaf)
    for bit in free:
        select(h,bit[0])
        got=[u for u in free if u[1]==bit[1] and chosen(u[0],h)]
        assert got==[bit]
        clear(h)
        assert not any(data.values())
    print('hierarchical selection:',len(free),'data bits tested')
def count():
    for k in [1,2,3]:
        cmds=list(product(range(4),repeat=k))
        x0=(0,)*len(cmds);q=[x0];seen={x0}
        for x in q:
            for i in range(k):
                y=tuple([0,1,b,1-b][c[i]] for b,c in zip(x,cmds))
                if y not in seen:q.append(y);seen.add(y)
        import math
        top=3*math.factorial(k)*2**(k*(k+1)//2)
        assert len(seen)<=top
        print('semigroup',k,len(seen),'bound',top)
if __name__=='__main__':
    count()
    for k in range(2,7):triangular(k)
    hierarchy()
