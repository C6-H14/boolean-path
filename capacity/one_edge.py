"""Independent physical iteration on graphs that are one edge from bipartite."""
from sparse_graph import build
from collections import Counter
def trial(k,h,J,s,limit=None):
    G,hit,d,P,e,D=build(k,h,J,s,mix=True)
    dmax=max(Counter(v for _,args in G.g.values() for v in args).values())
    V=list(G.g);ix={v:i for i,v in enumerate(V)}
    def expression(v):
        op,U=G.g[v];a=['x['+str(ix[u])+']' for u in U]
        if op=='0':return '0'
        if op=='N':return '('+a[0]+'&(1-'+a[1]+'))'
        return a[0] if op=='C' else '('+op.join(a)+')'
    step=eval('lambda x:['+','.join(map(expression,V))+']')
    t0=2*(hit+1)+3+1
    x=[1]*len(V);stops=[[None,None] for _ in d]
    for t in range(limit or (t0+100000)):
        for j in range(J):
            if not x[ix['u'+str(j)+'_R']]:
                if stops[j][t%2] is None:stops[j][t%2]=t
                assert t>=t0
            if t>=2 and t<t0:assert x[ix['u'+str(j)+'_sigma']]==1-t%2
        if t==t0:assert stops[0][0]==t
        if not any(x):break
        x=step(x)
    if limit is None:assert not any(x)
    print('k J q N fanout predicted first cut, all cuts, checked through physical tick:',k,J,1<<s,len(V),dmax,t0,stops,t,flush=True)
if __name__=='__main__':
    trial(2,1,2,2)
    trial(2,2,3,3,18000)
    trial(3,1,3,3,18000)
