"""Two-in, two-out all-length construction. Gates in original variables."""
from collections import Counter
def gates(q,M,mix=True,pad=0):
    h=(64*q-1).bit_length()
    a=((M-2*q)//(4*q))*4;R=M-a*q
    assert 4<=a<2**q and 2*q<=R<6*q and M%2==0 and q>=64
    rules={};base={};W='run'
    def put(t,g,x=None,y=None,side='O'):
        assert t not in rules
        rules[t]=(g,x,y);base[t]=side
        return t
    def aux(t,g,x=None,y=None):
        return put('@'+t,g,x,y,'E')
    def pair(t,g,x=None,y=None):return put(t,'copy',aux(t,g,x,y))
    def double(t,g,x,y):return put(t,g,aux('a'+t,*x),aux('b'+t,*y))
    def fork(root,depth,t):
        if not depth:return [root]
        return sum([fork(pair(t+u,'copy',root),depth-1,t+u) for u in ['a','b']],[])
    def wait(t,x,d):
        for i in range(d):x=pair(t+str(i),'copy',x)
        return x
    def guard(t,k):return wait(t,pair(t,'zero'),k-1)
    trunk=pair('trunk','copy',W);w=fork(trunk,4,'trunk')
    put('phase','diff',aux('phase','and','phase',w[0]),aux('zero','zero'))
    double('U','or',('diff','U','D'),('copy',guard('ug',12)))
    double('H','or',('diff',w[1],'D'),('and',w[2],'U'))
    echo=aux('echo','copy','H')
    join=aux('join','or','H',echo) if mix else aux('join','copy','H')
    put(W,'and',join,aux('self','copy',W))
    # Kb(t+1) goes to D and a delayed command. Ks(t+1) goes to Pb and dispatch.
    pair('D','diff','Kb',guard('dg',12))
    pair('D2','diff','Kb',guard('dx',12))
    pair('Pb','diff','Ks',guard('pg',10))
    pair('of','copy','Ks')
    pair('old','copy',w[3]);pair('fall','diff','old',w[4])
    pair('cl','or',wait('lag',put('of2','copy','@of'),2),'fall')
    pair('wipe','or','cl',guard('wipe0x',20))
    double('Z','or',('diff','Z','wipe'),('and',wait('cmd','D2',6),'phase'))
    # raw timer at t-4, tag at time t
    pair('rs','or','eR','eS')
    pair('seed','or','rs',pair('idle','copy','eI'))
    pair('plain','or',pair('norm','copy','eN'),pair('extra','copy','eC'))
    pair('Ps','or','plain','seed')
    pair('tag','copy','seed')
    wait('inj','tag',2);wait('del','extra',4)
    pair('pt','copy','Ps_hold')
    # Ps has two existing uses. Share the middle result of its OR gate.
    put('Ps_hold','copy','@Ps')
    pair('pt2','copy','pt')
    pair('no','diff','pt2','of')
    pair('yes','copy','of')
    pair('Zin','copy','Z')
    pair('Zin2','copy','Zin')
    wait('ts','tag',3)
    pair('rN','diff','no','ts2');pair('rC','and','no','ts2')
    pair('rR','diff','yes','Zin2');pair('rS','and','yes','Zin2')
    gl=guard('boot',6*h+60)
    pair('rI','diff',pair('later','copy',gl),gl)
    for l,n in zip('NCRSI',[q,q,R,R+2,12*q]):
        req=pair('ask'+l,'and','r'+l,w[5+'NCRSI'.index(l)])
        # t+5 request, p_h after 2+h+beta, effective event four ticks later
        beta=n-11-h
        assert 0<=beta<2**h
        J='J'+l;done=l+'p'+str(h)
        double(J,'diff',('or',J,req),('or',done,guard(l+'block',4*h+30)))
        jj=aux('j'+l,'copy',J)
        p=put(l+'p0','copy',jj)
        live=put(l+'l1','copy',jj)
        for j in range(h):
            v=l+'a'+str(j)
            double(v,'and',('xor',v,p),('copy',live))
            p=pair(l+'p'+str(j+1),'and' if beta>>j&1 else 'diff',p,v)
            if j+1<h:live=pair(l+'l'+str(j+2),'copy',live)
        pair('e'+l,'diff',done,guard(l+'quiet',3*h+20))
    for l,n in [('b',M),('s',q)]:
        P='P'+l;c='c'+l;r=l+str(2*n-2);L='L'+l
        ha=aux('ha'+l,'and',r,c);pa=aux('pa'+l,'copy',P)
        put(c,'or' if l=='b' else 'xor',ha,pa)
        put('K'+l,'and',ha,pa)
        double(L,'and',('or',L,P),('diff',w[10+(l=='s')],guard(l+'g',20)))
        double(l+'0','and',('xor',r,c),('copy',L))
        inject={}
        z=2*q+1
        if l=='b':inject={z:'inj1',z+2*q:'del3'}
        else:
            for j in range(q-2):
                if (2**q-a)>>(j+2)&1:
                    y=2*q-2-j
                    inject[y]='b'+str(z+j)
                    inject[y-q]='b'+str(z+j-q)
        for j in range(1,2*n-1):
            put(l+str(j),'xor' if j in inject else 'copy',l+str(j-1),inject.get(j),'E' if j%2 else 'O')
    if pad:
        assert pad>=len(rules)
        for j in range(pad-len(rules)):put('pad'+str(j),'zero')
    ids={t:i+1 for i,t in enumerate(rules)};ids[None]=0
    inv={'zero':15,'copy':12,'xor':9,'and':14,'or':8,'diff':13}
    rows=[];out=Counter()
    for i,t in enumerate(rules,1):
        g,x,y=rules[t]
        for v in [x,y]:
            if not v:continue
            assert v!=t and (base[t]!=base[v] or (mix and t=='@join' and v=='@echo'))
            out[v]+=1
        rows.append((i,t,inv[g],ids[x],ids[y]))
    assert max(out.values())<=2,out.most_common(6)
    return rows

def graph(N,mix=True):
    q=(N-1).bit_length();h=(64*q-1).bit_length()
    M=2*((N-117*h-1058-2*q)//4)
    return gates(q,M,mix,N)
