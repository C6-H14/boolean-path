"""Bounded indegree and outdegree. All updates are real synchronous Boolean
gates from complement one to complement zero. A macrostep is two ticks.
"""
from bounded_check import Graph,phase
from math import lcm
from collections import Counter
import sys
def tree(k,h):
    if h==0:return None
    t=tree(k,h-1)
    def insert(x):
        if x is None:return [t]*k
        return [insert(x[0])]+x[1:]
    return insert(t)
def prune(t,remain):
    if t is None:
        remain[0]-=1
        return None
    return [prune(child,remain) for child in t if remain[0]>0]
def build(k,h,J,s,debug=False,mix=False):
    if J is None:J=((k-1)*(k+1)**h+1)//k
    t=prune(tree(k,h),[J])
    G=Graph(); reports=[];parents={};inport={}
    def connect(t,level):
        if t is None:
            i=len(reports);name='y'+str(i);side=1-level%2
            d=(level+side-1)//2
            reports.append(d)
            if side:name=G.add('pad'+str(i),1,'C',name)
            return name,i
        name='g'+str(len(parents))
        parents[name]=level
        children=[connect(c,level+1) for c in t]
        for node,i in children[1:]:
            assert i not in inport
            inport[i]=(name,children[0][1])
        return G.add(name,1-level%2,'|',*(a for a,i in children)),children[0][1]
    root,leader=connect(t,0);assert leader==0 and len(reports)==J
    inport[leader]=(root,None)
    q=1<<s;w=max(1,((2 if mix else 1)*J-1).bit_length());b=max(1,(w-1).bit_length())
    assert q>=b+w
    D=(max(reports)+J+10*q+100).bit_length()+2
    A=max(reports)+6*q+6*D+30
    A+=A%2 # A+q+1 + 2^q*q + 3 + 1 must be even, so A must be odd
    A+=1
    event=A+q+1+(1<<q)*q+3+1
    assert event%2==0
    periods=[(1<<q)-(i<<b) for i in range(J*(2 if mix else 1))]
    for i,d in enumerate(reports):
        p='u'+str(i)+'_'
        r=p+'R'
        T=A-d
        assert T<1<<D and T>4*q+4*D+10
        def stage(v,op,*args):return G.half(p+v,op,*args)
        def lag(x,m,v):
            for j in range(m):x=stage(v+str(j),'C',x)
            return x
        def guard(v,m):return lag(stage(v+'z','C',('0',)),m,v)
        # Constant number of run taps, distributed by a copy chain with local
        # branches. Per-ladder taps run parallel to that ladder.
        rail=r
        def supply():
            nonlocal rail
            rail=stage('rail'+str(len(G.g)),'C',rail)
            return rail
        def clock(v,H,t0):
            pulse=stage(v+'start','C',supply())
            wire=stage(v+'rail','C',supply())
            for j,sel in enumerate(phase(H,t0%(1<<H)),1):
                a=p+v+'a'+str(j)
                stage(v+'a'+str(j),'&',('^',a,pulse),wire)
                pulse=stage(v+'p'+str(j),'C',('&' if sel else 'N',pulse,a))
                if j<H:wire=stage(v+'r'+str(j),'C',wire)
            return pulse
        def start(v):
            pulse=clock(v+'P',D,T)
            g=guard(v+'G',D)
            return stage(v,'|',('N',p+v,pulse),('&',g,supply()))
        S=start('S')
        low=lag(clock('low',s,T-D+s),D-s,'d')
        m=stage('M','C',('N',low,start('S2')))
        tail=p+'x'+str(q);c=p+'c'
        cm=G.add(p+'both',1,'&',tail,c)
        mm=G.add(p+'mm',1,'C',m)
        G.add(c,0,'|',cm,mm)
        O=G.add(p+'O',0,'&',cm,mm)
        oo=G.add(p+'oo',1,'C',O)
        y=G.add(p+'oy',0,'C',oo)
        U=stage('U','|',('N',p+'U',y),guard('Uinit',D))
        F=stage('F','|',('N',supply(),y),('&',supply(),U))
        if mix:
            sigma=G.add(p+'sigma',0,'N',G.add(p+'remember',1,'&',p+'sigma',supply()),G.add(p+'zero',1,'0'))
            tagged=stage('tag','C',('&',O,sigma))
        taps=[]
        a=G.add(p+'tap0',0,'C',oo)
        for j in range(1<<b):
            if j and j<w:a=stage('tap'+str(j),'C',a)
            num=i*(2 if mix else 1)
            if mix and j==0:taps.append(tagged)
            else:taps.append(a if num>>j&1 else stage('off'+str(j),'C',('0',)))
        for j in range(b):
            taps=[stage('or'+str(j)+'_'+str(v),'|',taps[v],taps[v+1]) for v in range(0,len(taps),2)]
        en=G.add(p+'enable',1,'N',supply(),S)
        G.add(p+'x1',0,'&',G.add(p+'sum',1,'^',tail,c),en)
        G.add(p+'x2',0,'&',G.add(p+'fix',1,'^',p+'x1',taps[0]),en)
        for j in range(3,q+1):stage('x'+str(j),'C',p+'x'+str(j-1))
        # y_i(t+1) sends data at even arrival times, a unique slot at odd ones.
        # mask(t) high if t+1+d is even or t+1+d == 2*i+1 (mod 2^D)
        even=clock('even',1,-2-d)
        own=clock('own',D,2*i+1-2-d)
        mask=stage('mask','|',('|',even,own),guard('MG',D+1))
        wnode,source=inport[i];offset=parents[wnode]//2
        W=G.add(p+'W',0,'C',wnode) if G.side[wnode] else stage('W','C',wnode)
        # W(t)=tree probe at virtual arrival t-1+offset. Q(t) low there only.
        H,slot=(1,0) if source is None else (D,2*source+1)
        samp=clock('sample',H,slot-offset)
        Q=stage('Q','|',('N',supply(),samp),guard('QG',D+2))
        rr=G.add(p+'rr',1,'C',r)
        hold=G.add(p+'hold',1,'|',Q,W)
        if mix and i==0:hold=G.add('join',1,'|',hold,G.add('echo',0,'C',hold))
        G.add(r,0,'&',rr,hold)
        G.add('y'+str(i),0,'&',rr,G.add(p+'report',1,'&',F,mask))
    if mix:
        bad=[(u,v) for v,(op,args) in G.g.items() for u in args if G.side[u]==G.side[v]]
        assert bad==[('u0_hold','join')] and all(len(z)<=k for f,z in G.g.values())
    else:G.check(k)
    out=Counter(x for op,args in G.g.values() for x in args)
    assert max(out.values())<=k,[a for a in out.items() if a[1]>k]
    if debug:print('receiver taps',inport,reports,'first common',event+q*lcm(*periods))
    return G,event+q*lcm(*periods),reports,periods,event,D
def trial(k,h,J,s,nsteps=None):
    G,hit,dist,periods,event,D=build(k,h,J,s)
    q=1<<s
    res=G.g
    vs=list(res);idx={v:i for i,v in enumerate(vs)}
    x=[1]*len(vs)
    assert all(len(args)<=2 or op=='|' for op,args in res.values())
    def f(v):
        op,args=res[v]
        a=['x['+str(idx[j])+']' for j in args]
        if op=='0':return '0'
        if op=='N':return '('+a[0]+'&(1-'+a[1]+'))'
        return a[0] if op=='C' else '('+op.join(a)+')'
    step=eval('lambda x:['+','.join(map(f,vs))+']')
    stopped=None;cut=[None]*J
    A=[j for j,v in enumerate(vs) if G.side[v]==0]
    for t in range(nsteps or (hit+1000)):
        if not any(x):stopped=t;break
        for i,d in enumerate(dist):
            r=x[idx['u'+str(i)+'_R']]
            if not r and cut[i] is None:cut[i]=t
            if i==0:assert r==int(t<=hit+1),(k,h,J,t,hit,cut)
            if t<=hit+1:
                assert r
                if t>2*D+12:
                    signal=x[idx['y'+str(i)]]
                    T=t+d
                    if T%2==0:
                        ok=(T>event and (T-event)%(q*periods[i])==0)
                        assert signal==1-int(ok),(t,i,T,signal,ok,event)
                    else:assert signal==int(T%(1<<D)==2*i+1),(t,i,T,signal)
        y=step(x);assert all(x[v]==y[v] for v in A)
        x=step(y)
    if not nsteps:assert stopped and all(cut)
    print('k h J q nodes',k,h,J,q,len(vs),'event',hit,'shutdown',cut,'all zero',stopped,'last tested',t,flush=True)
if __name__=='__main__':
    for args in [(2,1,2,2),(2,2,3,2),(2,2,4,2),(3,1,3,2),(3,2,4,2),(2,3,7,3,6000)]:
        trial(*args)
