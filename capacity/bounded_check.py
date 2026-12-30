"""Actual synchronous Boolean graph in complement variables. No external controller.
Use binary input OR merge tree with unequal depths (general fan-in is optional).
All A/B edges are verified bipartite. A(t) after every second physical tick.
"""
from math import lcm
from collections import Counter
class Graph:
    def __init__(self):
        self.side={};self.g={}
    def add(self,v,part,op,*args):
        assert v not in self.g
        self.side[v]=part
        self.g[v]=op,args
        return v
    def half(self,v,f,*args):
        pieces=[]
        for j,op in enumerate(args):
            if isinstance(op,str):op=('C',op)
            pieces.append(self.add(v+'.'+str(j),1,*op))
        return self.add(v,0,f,*pieces)
    def check(self,k):
        assert all(len(args)<=k and all(self.side[x]!=self.side[v] for x in args)
                   for v,(_,args) in self.g.items())
        assert all(op in ['&','|','C'] for v,(op,args) in self.g.items() if self.side[v]==0)
    def go(self,x):
        out={}
        for v,(op,args) in self.g.items():
            a=x[args[0]] if args else 0;b=x[args[-1]] if args else 0
            if op=='C':out[v]=a
            if op=='&':out[v]=a&b
            if op=='|':out[v]=int(any(x[u] for u in args))
            if op=='^':out[v]=a^b
            if op=='N':out[v]=a&(1-b)
            if op=='0':out[v]=0
        assert len(out)==len(self.g)
        return out
def phase(D,T):
    # Designed one stage at a time. No search over graph trajectories.
    seq=[1]*(2*D+4)
    choices=[]
    for i in range(1,D+1):
        level=1
        w=i-1+(T-D)%(1<<i)
        # Compute the level before sample w of stage i-1, using its first
        # i-1 transient bits and periodic residue. No large loop.
        num=sum(seq[:i-1])
        start=i-1+(T-D)%(1<<(i-1))
        num+=max(0,(w-1-start)//(1<<(i-1))+1)
        desired=level^(num&1)
        choices.append(desired)
        nextseq=[1]
        for b in seq[:-1]:
            nextseq.append(b&int(level==desired));level^=b
        seq=nextseq
        assert all(seq[t]==int((t-(T-D+i))%(1<<i)==0) for t in range(i,len(seq)))
    return choices
def leaf(G,j,J,s,D,T):
    q=1<<s;w=max(1,(J-1).bit_length());b=max(1,(w-1).bit_length())
    assert b+w<=q and T>=4*q+4*D+10 and T<1<<D
    P='m'+str(j)+'_'
    def gate(v,op,*args):return G.half(P+v,op,*args)
    def delay(x,d,name):
        for i in range(d):x=gate(name+str(i),'C',x)
        return x
    r='R';pulse=r
    for i,sel in enumerate(phase(D,T),1):
        a=P+'a'+str(i)
        gate('a'+str(i),'&',('^',a,pulse),r)
        pulse=gate('p'+str(i),'C',('&' if sel else 'N',pulse,a))
        if i==s:low=pulse
    low=delay(low,D-s,'lag')
    zero=gate('zero','C',('0',r))
    guard=delay(zero,D,'guard')
    S=gate('S','|',('N',P+'S',pulse),('&',guard,r))
    m=gate('M','C',('N',low,S))
    tail=P+'x'+str(q);c=P+'c'
    gate('c','|',('&',tail,c),m)
    O=gate('O','&',('&',tail,c),m)
    U=gate('U','|',('N',P+'U',O),S)
    F=gate('F','|',('N',r,O),('&',r,U))
    taps=[delay(O,i+1,'tap'+str(i)+'_') if j>>i&1 else zero for i in range(1<<b)]
    for lvl in range(b):
        taps=[gate('tree'+str(lvl)+'_'+str(i),'|',taps[i],taps[i+1]) for i in range(0,len(taps),2)]
    gate('x1','&',('^',tail,c),('N',r,S))
    gate('x2','&',('^',P+'x1',taps[0]),('N',r,S))
    for i in range(3,q+1):gate('x'+str(i),'C',P+'x'+str(i-1))
    return F
def example(J,s,steps,full=False):
    G=Graph();q=1<<s;D=(10*q+J+60).bit_length()+1
    # comb-shaped reduction with different root distances, not a depth test
    A=5*q+5*D+J+12
    reports=[];w=max(1,(J-1).bit_length());b=max(1,(w-1).bit_length())
    periods=[];arrival=[]
    for i in range(J):
        dist=min(i+1,J-1);length=dist+(dist%2==0)
        T=A-(length-1)//2
        f=leaf(G,i,J,s,D,T)
        if dist%2==0:f=G.add('extend'+str(i),1,'C',f)
        reports.append(f);periods.append((1<<q)-(i<<b))
        arrival.append((length-1)//2)
    root=reports.pop()
    while reports:
        idx=len(reports)-1
        root=G.add('join'+str(idx),1-idx%2,'|',reports.pop(),root)
    G.add('selfR',1,'C','R')
    G.add('R',0,'&','selfR',root)
    G.check(2)
    x={v:1 for v in G.g}
    event=A+q+1+(1<<q)*q+2
    moment=event+q*lcm(*periods)
    if full:steps=moment+q+6*D+J+30
    equal=[v for v in x if G.side[v]==0]
    stopped=None
    for t in range(steps):
        if not any(x.values()):stopped=t;break
        assert x['R']==int(t<=moment)
        if t<=moment:
            for i in range(J):
                p='m'+str(i)+'_'
                u=t+arrival[i]-event
                assert x[p+'F']==int(not(u>0 and u%(q*periods[i])==0)),(t,i,u,x[p+'F'],event)
        y=G.go(x)
        assert all(x[v]==y[v] for v in equal)
        x=G.go(y)
    if full:assert stopped is not None and stopped>moment
    print('J,q,V,periods,first global stop signal,full zero (macrosteps)',J,q,len(x),periods,moment,stopped,'tested',t)
if __name__=='__main__':
    example(2,2,0,True)
    example(3,2,0,True)
    example(4,2,0,True)
    example(5,3,9000)
