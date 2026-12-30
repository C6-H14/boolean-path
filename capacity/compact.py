"""Finite, checked embedding for a small serial counter. Independent of the
asymptotic wiring proof. The random choices are deterministic; re-check
the induced graph rather than trusting the route generator."""
import sys,random,collections,serial_test
def circuit(n):
    net,history=serial_test.run(n,export=True)
    # move clock fanout to a few extra clock nodes, paying one frame.
    net['V']=[('K',15)]
    for target in ['K','Bit','Mark','Carry']:
        net[target].remove(('K',19));net[target].append(('K',27))
    for node in ['aRaw','newcRaw']:
        net[node]=[(v,d+8 if v=='K' else d) for v,d in net[node]]
    count=0
    for v in list(net):
        tmp=[]
        for u,d in net[v]:
            if u=='K' and v!='K' and d>=15:
                name='copy'+str(count//5);count+=1
                net[name]=[('K',8)]; history[name]=history['K']
                u=name;d-=8
            tmp.append((u,d))
        net[v]=tmp
    return net,history
def build(n,k=26,seed=1,base=None):
    net,hist=circuit(n) if base is None else (base,None)
    rng=random.Random(seed)
    q=1<<k;m=q-1
    hops=[(1<<i) for i in range(k-1)]
    near=[(1<<i) for i in range(k)]+[-(1<<i) for i in range(k)]
    def neigh(v):return {(v+j)&m for j in near}
    roots={}
    used=set()
    for v in net:
        while True:
            addr=0 if v=='V' else rng.randrange(q)
            if v in ("BitEnd","MarkEnd"):addr=roots[v[:-3]+"2"]+1;break
            if addr not in used and not neigh(addr)&used:break
        roots[v]=addr;used.add(addr)
    if m in used or (neigh(m)&used)!={0}:raise RuntimeError("reserved")
    used.add(m)
    parts=[]
    for v,inputs in net.items():
        for u,d in inputs:
            parts.append([u,v,d,None,None])
    # one dedicated first/last hop at each end
    for v,addr in roots.items():
        pr=[(p,i) for p in parts for i in [0,1] if p[i]==v]
        for attempt in range(500):
            seen=set(used)
            cand=hops[:];rng.shuffle(cand)
            for p,i in pr:
                for s in cand:
                    x=(addr+(-s if i else s))&m
                    if x not in seen and neigh(x)&seen=={addr}:break
                else:break
                p[3+i]=x;seen.add(x)
            else:
                used=seen;break
        else:raise RuntimeError(('fanout',v,len(pr)))
    routes=[]
    for u,v,d,x,y in parts:
        target=y+q*(d-(x<roots[u])-(y>roots[v]))
        def free(z,a,b=None):
            if z in used:return False
            for off in near:
                w=(z+off)&m
                if w!=a and w!=b and w in used:return False
            return True
        path=[x];unfold=x
        while target-unfold>q//2:
            for _ in range(500):
                dx=hops[-1-rng.randrange(min(k-1,5+_//6))]
                z=(unfold+dx)&m
                if not free(z,path[-1]):continue
                if target-unfold-dx<q//2 and (target-unfold-dx).bit_count()<6:continue
                break
            else:raise RuntimeError(('stuck',u,v,len(path),target-unfold))
            path.append(z);used.add(z);unfold+=dx
        delta=target-unfold
        cols=[s for s in hops if s&delta]
        assert sum(cols)==delta
        for _ in range(2000):
            rng.shuffle(cols)
            z=path[-1];extra=[]
            for l,s in enumerate(cols[:-1]):
                prev=z;z=(z+s)&m
                if not free(z,prev,y if l==len(cols)-2 else None):break
                extra.append(z)
            else:
                path.extend(extra);used.update(extra);path.append(y);break
        else:raise RuntimeError('stitch')
        routes.append((u,v,d,path))
    return roots,routes
def assemble(n,k,roots,routes):
    net,hist=circuit(n)
    assert collections.Counter((v,u,d) for u,v,d,p in routes)==collections.Counter((v,u,d) for v in net for u,d in net[v])
    q=1<<k;start={}
    for v,x in roots.items():start[x]=hist[v][-2:]
    wanted=set()
    for u,v,d,path in routes:
        last=roots[u];elapsed=0
        for x in path:
            assert x not in start
            wanted.add((last,x));elapsed+=int(x<last);last=x
            start[x]=[hist[u][(-2-elapsed)%len(hist[u])],hist[u][(-1-elapsed)%len(hist[u])]]
        wanted.add((last,roots[v]));elapsed+=int(last>roots[v])
        assert elapsed==d
    assert roots['V']==0
    

    start[q-1]=[0,0];wanted.add((q-1,0))
    found={(x,(x+(1<<j))%q) for x in start for j in range(k) if (x+(1<<j))%q in start}
    assert wanted==found, (len(wanted-found),len(found-wanted))
    print('verified every edge:',len(found),'addresses:',len(start),'q:',q,'N:',52*q+5)
    return start,sorted(found),{v:x for v,x in roots.items()}
def export(n,k,seed,out):
    roots,routes=build(n,k,seed)
    start,edges,index=assemble(n,k,roots,routes)
    with open(out,'w') as f:
        print(n,k,len(start),len(edges),*[index[i] for i in ['K','Bit','Mark','Carry']],file=f)
        for x in sorted(start):print(x,*map(int,start[x]),file=f)
        for e in edges:print(*e,file=f)
if __name__=='__main__':
    n,k,seed=map(int,sys.argv[1:4]);export(n,k,seed,sys.argv[4])
