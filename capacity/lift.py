"""A finite certificate giving one working ring per n=2^(2a+1)+2.
The generator in scalable.py handles a single base. This file performs the
lift, rechecks all edges and computes the two true history bits at each node.
"""
from scalable import verify
import json, compact, sys
def lift(U):
    assert U.bit_count()==1 and U%6==4 and U>=4
    data=json.load(open('examples/base.json'))
    print('base certificate',verify(data))
    h=data['k'];H=1<<h;q=H*U;k=q.bit_length()-1
    n=U//2+2
    net,hist=compact.circuit(n)
    root=data['roots']
    roots={v:root[v]*U for v in net}
    routes=[];bulk={}
    for u,v,d,p in data['paths']:
        if u in roots and v in roots:
            routes.append((u,v,d,[x*U for x in p]))
        else:bulk[u,v]=p
    for tag,dest in [('Bit','b'),('Mark','m')]:
        line=[z*U for z in bulk.pop((tag,tag+'5'))]
        for i in range(U//2+1):
            u=tag+str((i-1)%6);v=tag+str(i%6)
            line.extend(x*U+i for x in [root[u]]+bulk[u,v]+[root[v]])
        for i in range(6):del bulk[tag+str((i-1)%6),tag+str(i)]
        line.extend(x*U for x in [root[tag+'End']]+bulk.pop((tag+'End',dest)))
        routes.append((tag,dest,64*n-48,line))
    assert not bulk
    return n,k,roots,routes
if __name__=='__main__':
    for U in (map(int,sys.argv[1:]) if len(sys.argv)>1 else [4,16,64]):
        n,k,roots,routes=lift(U)
        start,edges,index=compact.assemble(n,k,roots,routes)
        print('U',U,'n',n,'checked')
        if U==4:
            with open('/tmp/lift4.dat','w') as f:
                print(n,k,len(start),len(edges),*[index[i] for i in ['K','Bit','Mark','Carry']],file=f)
                for x in sorted(start):print(x,*map(int,start[x]),file=f)
                for e in edges:print(*e,file=f)
