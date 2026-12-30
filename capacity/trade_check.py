from recursive import budget,limited,width,parameters
def examine(N,D):
    M=4*((2*N-4*(N-1).bit_length()-D)//16)
    Q=limited(M,D)
    a,b=budget(N,D,False),budget(N,D,True)
    assert len(a)==len(b)==N
    assert sum(t!=u for t,u in zip(a,b))==1
    def count(tab):return sum(x[2].bit_count()%2 for x in tab)
    assert len(Q)>=1 and count(a)+1==count(b)<=1000*(len(Q)+1)
    assert width(M,Q)==len([t for t in a if not t[1].startswith('pad')])
    print('N,D,M,q,non-affine(sep/mix)',N,D,M,Q,count(a),count(b))
for D in [7600,10000,14000]:examine(60000,D)
# Compare truncation depths using exact integers without materialising the huge graph.
N=2**2030
for D in [16000,250000]:
    M=4*((2*N-4*(N-1).bit_length()-D)//16)
    Q=limited(M,D)
    assert len(Q)==(2 if D==16000 else 1)
    assert width(M,Q)<=N
    print('log N,D,q,slack',2030,D,Q,N-width(M,Q))
