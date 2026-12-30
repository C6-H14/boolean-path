"""Incremental synchronous original-variable checking of nested controllers."""
from recursive import table,parameters,width
from collections import defaultdict
import sys

def sample(M,Q,steps,fire=False,early=False):
    level,d=parameters(M,Q)
    rows=table(M,Q)
    assert len(rows)==width(M,Q)
    other=table(M,Q,False)
    assert [a[1] for a,b in zip(rows,other) if a!=b]==['@join']
    del other
    names={n:i for i,n,*_ in rows};g=[(0,0,0)]+[v[2:] for v in rows]
    uses=[[] for _ in g]
    for i,(_,a,b) in enumerate(g):
        if a:uses[a].append(i)
        if b:uses[b].append(i)
    x=[0]*len(g);diff=list(range(1,len(g)))
    hits=defaultdict(list)
    ready=d+81
    for D,q,p,a,l in reversed(level):ready+=9+4*q
    first=ready+8+M
    if steps<0:steps=first+(-steps)*M+30
    inspect=['bP','run','D','U','H','bK','long','fast','cmd']
    for i in range(1,len(level)+2):
        k=str(i)
        inspect.extend([k+'ready',k+'req',k+'done'])
        if i<=len(level):inspect.extend([k+'seen',k+'evS',k+'evC',k+':P',k+':K',k+'watch'])
    watch=[(t,names[t+'.1' if 'ev' in t else t]) for t in inspect]
    for j in range(2*steps):
        t=j//2;s=j%2
        if t>60:
            for key,i in watch:
                if x[i] == int(key in ('run','H')):hits[s,key].append(t)
        if t>=first+1 and not fire and not early:
            a,b=divmod(t-first-1,M)
            z=1-x[names['b'+str(2*M-2)]]
            assert z==(a>>b)&1,(t,s,z,a,b,hits[s,'bP'][:4])
        for i,(D,q,p,a,l) in enumerate(level,1):
            k=str(i)
            if hits[s,k+'evS']:
                dt=t-hits[s,k+'evS'][-1]-1
                if 0<=dt<q*a:
                    m,b=divmod(dt,q)
                    z=1-x[names[k+':'+str(2*q-2)]]
                    assert z==((2**q-a+m)>>b)&1,(M,Q,t,s,i,dt,m,b,z)
        toggle=[i for i in diff if ((g[i][0]>>(2*x[g[i][1]]+x[g[i][2]]))&1)!=x[i]]
        # Synthetic test only: replace K at the first top event,
        # or force a cut after a request has departed.
        nt=(j+1)//2
        for key,val in ([('bK',0)] if fire and nt in (first+1,) else [])+([('run',1),('U',1)] if early and nt==first+M//2 else []):
            idx=names[key]
            if x[idx]==val and idx in toggle:toggle.remove(idx)
            elif x[idx]!=val and idx not in toggle:toggle.append(idx)
        for i in toggle:x[i]^=1
        diff={a for i in toggle for a in uses[i]}|{names['bK'],names['run'],names['U']}
    for s in [0,1]:
        if 'debug' in sys.argv:
            for key in inspect:print(s,key,hits[s,key][:12])
        assert hits[s,'1ready']==[ready],(ready,hits[s,'1ready'])
        if not early:
            expected=list(range(first,steps,M))
            if fire and not s:expected=[first]+list(range(first+M+2,steps,M))
            assert hits[s,'bP']==expected,(M,s,first,hits[s,'bP'][:10])
        if early:assert all(x[1:]),[v for i,v,*_ in rows if not x[i]][:20]
        for i,(D,q,p,a,l) in enumerate(level,1):
            k=str(i)
            rq=hits[s,k+'req']
            assert hits[s,k+'seen']==[t+5+l for t in rq if t+5+l<steps]
            assert hits[s,k+'done']==[t+D for t in rq if t+D<steps]
    print('nested',M,Q,'N',len(rows),'duration',steps,'first',first,'fire',fire,'cut',early,'OK',flush=True)
if __name__=='__main__':
    sample(100,None,-5)
    sample(1120,None,-3)
    sample(1200,[64],-3)
    sample(1552,[64],-3,True)
    sample(1900,[64],-4,False,True)
    sample(1400,[65],-4)
    if 'full' in sys.argv:
        sample(25312,[1200,64],-3)
        sample(36280,[1552,64],-4,True)
        sample(36280,[1552,64],-4,False,True)
