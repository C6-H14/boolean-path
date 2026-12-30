"""Certified base on H layers. Two paths replicated over columns 0..U/2."""
import compact, sys, collections, json
def fixed():
    net,_=compact.circuit(2)
    for tag,dest in [('Bit','b'),('Mark','m')]:
        assert net[dest]==[(tag,80)]
        net[dest]=[(tag+'End',8)]
        for i in range(6):
            net[tag+str(i)]=[(tag+str((i-1)%6),64)]
        net[tag+'5'].append((tag,8))
        net[tag+'End']=[]
    return net
def generate(k,seed):
    net=fixed()
    roots,paths=compact.build(2,k,seed,base=net)
    return {'k':k,'roots':roots,'paths':paths}
def verify(base):
    k,roots,paths=[base[i] for i in ('k','roots','paths')]
    H=1<<k;S=set(roots.values());target=set()
    assert roots['V']==0 and len(S)==len(roots) and set(roots)==set(fixed())
    for tag in ('Bit','Mark'):
        u=roots[tag+'2'];v=roots[tag+'End']
        assert u+1==v
        target.add((u,v))
    assert collections.Counter((u,v,d) for u,v,d,p in paths)==collections.Counter((u,v,d) for v,E in fixed().items() for u,d in E)
    for u,v,d,p in paths:
        assert p
        assert len(p)==len(set(p)) and S.isdisjoint(p)
        S.update(p)
        seq=[roots[u]]+p+[roots[v]]
        assert sum(a>b for a,b in zip(seq,seq[1:]))==d
        target.update(zip(seq,seq[1:]))
    assert min(S)>=0 and max(S)<H-1
    got={(x,(x+(1<<i))%H) for x in S for i in range(k) if (x+(1<<i))%H in S}
    assert got==target,(list(got-target)[:3],list(target-got)[:3])
    return len(S),len(got)
if __name__=='__main__':
    k,limit=map(int,sys.argv[1:3])
    for seed in range(1,limit+1):
        try:
            data=generate(k,seed)
            stats=verify(data)
        except (AssertionError,RuntimeError) as e:
            if seed<4:print('retry',seed,e,flush=True)
            continue
        print('success k seed V E',k,seed,*stats,flush=True)
        json.dump(data,open(sys.argv[3],'w'),separators=(',',':'))
        break
