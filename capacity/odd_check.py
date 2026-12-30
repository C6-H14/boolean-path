def calc(k,case):
 def h(i):return i in ({-1,1,3} if not case else {-5,-3,-1,1,3})
 def rank(x):
    d={}
    for v in x:
        while v:
            i=v.bit_length()
            if i not in d:d[i]=v;break
            v^=d[i]
    return len(d)
 rows=[sum(h(j-i)<<j for j in range(k)) for i in range(k)]
 cols=[sum(h(j-i)<<i for i in range(k)) for j in range(k)]
 wait=[(1,1)];seen=set(wait)
 for x,y in wait:
    for i in range(k):
        z=(x^(((x&rows[i]).bit_count()&1)<<i),y^(((y&cols[i]).bit_count()&1)<<i))
        if z not in seen:wait.append(z);seen.add(z)
 counts=[len([x for x,y in wait if y==1<<i]) for i in range(k)]
 ranks=[rank([x for x,y in wait if y==1<<i]) for i in range(k)]
 assert ranks==[5]*6
 assert len(wait)==(1344 if case else 1953)
 print('case',case,'orbit',len(wait),'counts',counts,'ranks',ranks)
def check(m):
 mask=(1<<m)-1
 def B(x):return ((x<<1)^(x>>1)^(x&1))&mask
 p=(2*mask+1)//3
 assert B(p)==1
 def R(x):
    y=0
    for i in range(m-1,0,-1):y|=(((x>>i)^(y>>(i+1)))&1)<<(i-1)
    if (B(y)^x)&1:y^=p
    assert B(y)==x
    return y
 def E(x):return x^p*(x&1)
 def S(x):return E(R(x))
 def S2(x):return E(R(R(x)))
 def inv(x):return B(x)^((B(x)&1))
 def mod(x):return (x&p).bit_count()&1
 b=((m+1)&-(m+1))-1
 x=p
 for _ in range(b):x=R(x)
 assert x&1
 for j in range(1,m):
    x=1<<j
    assert inv(S(x))==x
    assert S2(x^(2*mod(x)))==S(S(x))
 for j in range(-5,6):
    x=2
    for _ in range(abs(j)):x=(S if j<0 else inv)(x)
    assert mod(x)==(j in ({-1,1,3} if m%8==7 else {-5,-3,-1,1,3}))
for a in range(2):calc(6,a)
for m in range(7,260,4):check(m)
print('Physical single-class identities passed m=7,11,...,259')
