"""Programmable recursive clocks. Binary gate table in original variables.
A list Q of tested clock widths may shorten the finite test, see parameters().
"""
from collections import Counter
def parameters(M,Q=None):
    assert M%4==0 and M>=100
    level=[];d=M-20
    while (Q is None and d>1100) or (Q is not None and len(level)<len(Q)):
        if Q is None:
            q=max(64,d.bit_length())
            while q>64 and (q-1)*2**(q-1)>=d:q-=1
        else:q=Q[len(level)]
        b,t=divmod(d-9,q)
        p=(b-1)%16+1
        a=b-p
        assert q>=64 and 16<=a<2**q and a%16==0
        l=t+1
        level.append((d,q,p,a,l))
        d=q-20
    assert d>=44
    assert M>4*sum(q for _,q,*_ in level)+10*len(level)+8
    return level,d

def table(M,Q=None,mix=True,pad=0):
    level,d=parameters(M,Q)
    rules={};base={};name='';nxt=0
    def put(t,g,x=None,y=None,side='O'):
        assert t not in rules,t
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
        for i in range(d):x=pair(t+'.'+str(i),'copy',x)
        return x
    def guard(t,k):return wait(t,pair(t,'zero'),k-1)
    def tree(t,v,depth):
        assert len(v)<=2**depth and v
        while depth:
            if len(v)%2:v.append(None)
            v=[pair(t+'.'+str(depth)+'.'+str(i),'or' if y else 'copy',x,y)
               for i,(x,y) in enumerate(zip(v[::2],v[1::2]))]
            depth-=1
        return v[0]
    bus={};offset=0
    def addbus(i,u):
        assert i not in bus
        bus[i]=u
    def ring(k,n,trig,top=False):
        P=k+'P';c=k+'c';r=k+str(2*n-2);L=k+'L'
        ha=aux('ha'+k,'and',r,c);pa=aux('pa'+k,'copy',P)
        put(c,'or' if top else 'xor',ha,pa)
        put(k+'K','and',ha,pa)
        if top:double(L,'and',('or',L,P),('diff',trig,guard(k+'g',30)))
        else:double(L,'diff',('or',L,P),('or',trig,guard(k+'g',30)))
        double(k+'0','and',('xor',r,c),('copy',L))
        if not top:put(k+'read','copy','@a'+k+'0')
    def line(k,n,inject):
        for j in range(1,2*n-1):
            put(k+str(j),'xor' if j in inject else 'copy',k+str(j-1),inject.get(j),'E' if j%2 else 'O')
    # Root. Child return to P = 8. P to request = 12 (+2 on phase zero overflow).
    W='run';w=fork(pair('trunk','copy',W),3,'trunk')
    put('phase','diff',aux('phase','and','phase',w[0]),aux('zero','zero'))
    double('U','or',('diff','U','D'),('copy',guard('ug',32)))
    double('H','or',('diff',w[1],'D'),('and',w[2],'U'))
    echo=aux('echo','copy','H')
    join=aux('join','or','H',echo) if mix else aux('join','copy','H')
    put(W,'and',join,aux('self','copy',W))
    ring('b',M,w[3],True)
    pair('D','diff','bK',guard('dg',32))
    pair('long','and','bK','phase')
    last=wait('rr','1done',7)
    pair('bP','diff',last,guard('rootg',20 if level else d+10))
    put('bP2','copy','@bP')
    mark=pair('rootstart','or','bP2',wait('rrdy','1ready',8))
    fast=pair('fast','diff',pair('mark','copy',mark),'long')
    slow=wait('slow','long',5)
    cmd=pair('cmd','or',wait('fastwait',fast,2),slow) # t+6
    pair('go','and',wait('runreq',cmd,4),w[4])
    pair('1req','diff','go',guard('gate',50))
    # Programmable stages
    for i,(D,q,p,a,l) in enumerate(level,1):
        k=str(i);child=str(i+1);pre=k+'p.'
        # Use ':' before DATA indices for non-root rings to avoid name clashes
        k0=k+':'
        slots=['B'+str(j) for j in range(4)]+['R'+str(j) for j in range(1,p)]+['S','C','N']
        leaves=fork(child+'done',5,k+'fork')
        event={};actions=[]
        for j,t in enumerate(slots):
            latch=k+'arm'+t;issue=k+'issue'+t
            double(latch,'diff',('or',latch,issue),('or',leaves[j],guard(k+'guard'+t,32)))
            token=pair(k+'tok'+t,'and',leaves[j],latch)
            event[t]=wait(k+'ev'+t,token,2)
            actions.append(issue)
        req=tree(k+'combine',actions,5)
        pair(child+'req','diff',req,guard(k+'off',50))
        # Event time is t. Issue at t+6, lower request at t+12
        def issue(t,x,r=6):
            pair(k+'issue'+t,'copy',wait(k+'delay'+t,x,r-1))
        issue('B3',child+'ready',14)
        for j in range(3):issue('B'+str(j),event['B'+str(j+1)])
        pair(k+'ready','diff',event['B0'],guard(k+'warm',30))
        for j in range(p-1,0,-1):
            issue('S' if j==1 else 'R'+str(j-1),event['R'+str(j)])
        issue('S' if p==1 else 'R'+str(p-1),k+'seen')
        # P must be available at same time as evS, evC, evN (token+2)
        # reuse token via second edge into an OR tree
        regular=pair(k+'one','or',k+'tokS',k+'tokC')
        pair(k0+'P','or',regular,pair(k+'two','copy',k+'tokN'))
        put(k+'P2','copy','@'+k0+'P')
        pair(k+'Kd','copy',k0+'K')
        ring(k0,q,k+'Kd')
        pair(k+'done','diff',k+'Kd',guard(k+'doneguard',30))
        normal=pair(k+'next','diff',pair(k+'P3','copy',k+'P2'),k0+'K')
        seed=wait(k+'ss',event['S'],2)
        issue('C',pair(k+'C','and',normal,seed),3)
        issue('N',pair(k+'N','diff',normal,seed),3)
        double(k+'watch','diff',('or',k+'watch',k+'req'),('or',k+'seen',guard(k+'zg',32)))
        pair(k+'seen','and',k0+'read',k+'watch')
        # Bus allocation and countdown marker
        z=offset+2*q+1
        offset+=4*q+4
        addbus(z,wait(k+'ins',event['S'],2))
        addbus(z+2*q,wait(k+'clr',event['C'],2))
        dst={}
        for j in range(2,q-2):
            if (2**q-a)>>(j+2)&1:
                y=2*q-2-j
                dst[y]=z+j
                dst[y-q]=z+j-q
        inj={y:'b'+str(v) for y,v in dst.items()}
        delay=3+int(l==q)
        y=2*q-1-2*min(l,q-1)
        origin=wait(k+'mrk',k+'req',delay-1)
        if y not in inj:inj[y]=pair(k+'pulse','copy',origin)
        else:
            v=dst[y];assert v%2==0
            src=aux(k+'pulse','copy',origin)
            addbus(v,src);addbus(v+1,put(k+'pulse','copy',src))
        line(k0,q,inj)
    line('b',M,bus)
    baseid=str(len(level)+1)
    pair(baseid+'done','copy',wait('basechain',baseid+'req',d-1))
    gl=guard('basestart',d+80)
    pair(baseid+'ready','diff',pair('late','copy',gl),gl)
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
            assert v!=t and (base[t]!=base[v] or (mix and t=='@join' and v=='@echo')),(v,t)
            out[v]+=1
        rows.append((i,t,inv[g],ids[x],ids[y]))
    assert max(out.values())<=2,out.most_common(6)
    return rows

def width(M,Q=None):
    level,d=parameters(M,Q)
    N=2*M+4*d+614+(0 if level else 2*(d-10))
    for D,q,p,a,l in level:
        j=p+6
        N+=2*q+527+85*j+2*sum((j-1)//(1<<i)+1 for i in range(1,6))+2*(l==q)
    return N

def choose(N):
    for M in range(4*(N//8),99,-4):
        if width(M)<=N:return M
    raise ValueError('insufficient budget')
def graph(N,mix=True):
    return table(choose(N),None,mix,N)

def limited(M,loss):
    """Clock list truncated at the first delay that can be paid for in full."""
    levels,d=parameters(M)
    return [q for D,q,*_ in levels if D>max(1100,loss//100)]

def budget(N,loss,mix=True):
    # Conservative choice: ceil(log N) in place of log N.
    M=4*((2*N-4*(N-1).bit_length()-loss)//16)
    if not 0<loss<=N//4 or M<=1120:raise ValueError('parameters too small')
    Q=limited(M,loss)
    if width(M,Q)>N:raise ValueError('insufficient slack at finite N')
    return table(M,Q,mix,N)
