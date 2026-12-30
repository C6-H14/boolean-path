"""Verify all late-last-central restrictions on complete finite state spaces.
L and R are arm lengths. Complement gates. No external signals after time 0.
"""
def v(x):return (x&-x).bit_length()-1
def test(l,r,g):
    d,e=v(l+1),v(r+1)
    m,n=l>>(d+1),r>>(e+1)
    c=(m%2,n%2)
    if g=='OR' and max(d,e)>0:return 0
    if g=='AND' and d==e and d>0:return 0
    if g=='B' and d<e:return 0
    if g=='D' and d>e:return 0
    if d==e and d and g in ('B','D') and c[0]==c[1]:return 0
    if d or e:return None
    if not evalgate(*c,g):return 0
    def k(m):return (1<<v(m+m%2))-1
    x,y=k(m),k(n)
    if (x<=y,y<=x)==c:return min(x,y)
def evalgate(a,b,g):
    return {'AND':a&b,'OR':a|b,'B':(~a)&b,'D':a&(~b)}[g]
def verify(N):
    tests=0;states=0
    for l in range(1,N-1):
        r=N-1-l
        for g in ['AND','OR','B','D']:
            bound=test(l,r,g)
            if bound is None:continue
            for parity in (0,1):
                space=range(parity,N,2)
                states+=1<<len(space);tests+=1
                edges={};height={0:0}
                for mask in range(1<<len(space)):
                    init=sum(((mask>>i)&1)<<j for i,j in enumerate(space))
                    z=init
                    for _ in range(2):
                        x=(z<<1)&((1<<N)-1);y=z>>1
                        z=((x^y)&~(1<<l))|(evalgate(x,y,g)&(1<<l))
                    edges[init]=z
                for x in edges:
                    stack=[]
                    while x not in height:
                        height[x]=-1;stack.append(x);x=edges[x]
                    if height[x]>=0:
                        for a in reversed(stack):
                            height[a]=height[x]+1;x=a
                            assert height[a]<=bound+2+(max(l,r)+1 if l%2 or r%2 else 0),(l,r,g,bound,height[a],a)
    return tests,states
if __name__=='__main__':
    t=s=0
    for n in range(3,22):
        x,y=verify(n);t+=x;s+=y
    print('all short arms N=3..21, rejected gate/phase choices:',t,'checkerboard states:',s)
