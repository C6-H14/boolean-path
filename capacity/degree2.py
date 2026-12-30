"""The clock tower with at most two inputs AND at most two uses per node.
Original truth tables. 'O' nodes are stored registers, 'E' intermediate gates.
"""
from tower import sizes,periods
from collections import Counter
def gates(b,h,mix=True):
    m=sizes(b,h-1) if h>1 else [b]
    assert b>=4 and b&(b-1)==0 and h>=1 and b>2*h
    assert m[-1]<3000000
    rules={};base={};W='run'
    def put(t,g,x=None,y=None,side='O'):
        assert t not in rules
        rules[t]=(g,x,y);base[t]=side
        return t
    def aux(t,g,x=None,y=None):
        return put('@'+t,g,x,y,'E')
    def pair(t,g,x=None,y=None):return put(t,'copy',aux(t,g,x,y))
    def double(t,g,a,b):return put(t,g,aux('a'+t,*a),aux('b'+t,*b))
    def fork(root,depth,t):
        if not depth:return [root]
        return sum([fork(pair(t+u,'copy',root),depth-1,t+u) for u in ['a','b']],[])
    trunk=pair('trunk','copy',W)
    w=fork(trunk,(h+6-1).bit_length(),'trunk')
    D='D'+str(h-1); R='R'+str(h-1)
    put('phase','diff',aux('phase','and','phase',w[0]),aux('zero','zero'))
    double('U','or',('diff','U',D),('copy',R))
    double('H','or',('diff',w[1],D),('and',w[2],'U'))
    echo=aux('echo','copy','H')
    join=aux('join','or','H',echo) if mix else aux('join','copy','H')
    put(W,'and',join,aux('self','copy',W))
    for j in range(b+1):
        if j==0:pair('F0','zero')
        else:pair('F'+str(j),'copy','F'+str(j-1))
    xi=('diff','X'+str(b-1),'F'+str(b))
    e=aux('xi',*xi);k=aux('ew','copy',w[3])
    put('X0','and',e,k);put('Xcopy','and',e,k)
    double('X1','or',('diff','X0','Z'),('copy','Y2'))
    for j in range(2,b):pair('X'+str(j),'copy','X'+str(j-1))
    pair('Y1','and','X0','ZZ');pair('Y2','copy','Y1')
    pair('old','copy',w[4]);pair('boot','diff','old',w[5])
    double('T','or',xi,('copy','boot'))
    double('Z','or',('diff','Z','T'),('and','DD','phase'))
    put('ZZ','or','@aZ','@bZ')
    pair('SS','zero');pair('RR','copy','SS')
    pair('DD','diff','K'+str(h-1),'RR')
    for i,n in enumerate(m):
        k=str(i);P='Xcopy' if i==0 else 'D'+str(i-1)
        pair('S'+k,'zero');pair('R'+k,'copy','S'+k)
        r=f'd{k}_{n-1}'
        ha=aux('ha'+k,'and',r,'c'+k)
        pa=aux('pa'+k,'copy',P)
        put('c'+k,'or',ha,pa)
        put('K'+k,'and',ha,pa)
        pair('D'+k,'diff','K'+k,'R'+k)
        double('L'+k,'and',('or','L'+k,P),('diff',w[6+i],'S'+k))
        double('d'+k+'_0','and',('xor',r,'c'+k),('copy','L'+k))
        for j in range(1,n):pair(f'd{k}_{j}','copy',f'd{k}_{j-1}')
    ids={t:i+1 for i,t in enumerate(rules)}
    ids[None]=0
    inv={'zero':15,'copy':12,'xor':9,'and':14,'or':8,'diff':13}
    rows=[];out=Counter()
    for i,t in enumerate(rules,1):
        g,x,y=rules[t]
        for a in [x,y]:
            if not a:continue
            assert a!=t and (base[t]!=base[a] or (mix and t=='@join' and a=='@echo'))
            out[a]+=1
        rows.append((i,t,inv[g],ids[x],ids[y]))
    assert max(out.values())<=2,out.most_common(3)
    return rows

if __name__=='__main__':
    for b,h in [(4,1),(8,1),(8,2),(16,1)]:
        a=gates(b,h);print(b,h,len(a),len(a)-2*sum(sizes(b,h)[:-1]))
